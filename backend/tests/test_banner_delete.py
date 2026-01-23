"""Tests for banner deletion behavior and version handling."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from fastapi.testclient import TestClient

import app.main as main_app
import app.services as services


@dataclass
class FakeBanner:
    id: str
    image_key: str
    image_url: str
    text: str
    style: str
    language: str
    prompt: str
    created_at: datetime
    parent_id: str | None = None
    root_id: str | None = None
    version_number: int = 1
    edit_prompt: str | None = None


class FakeBannerStore:
    def __init__(self, records: list[FakeBanner]) -> None:
        self.records = {record.id: record for record in records}

    async def get(self, session: object, banner_id: str) -> FakeBanner | None:
        return self.records.get(banner_id)

    async def get_version_chain(self, session: object, banner_id: str) -> list[FakeBanner]:
        banner = self.records.get(banner_id)
        if not banner:
            return []
        root_id = banner.root_id or banner.id
        versions = [
            record for record in self.records.values() if record.id == root_id or record.root_id == root_id
        ]
        return sorted(versions, key=lambda record: record.version_number, reverse=True)


class FakeObjectStore:
    def __init__(self) -> None:
        self.deleted_keys: list[str] = []

    async def ensure_bucket(self) -> None:
        return

    async def delete(self, key: str) -> None:
        self.deleted_keys.append(key)


class DummySession:
    def __init__(self, store: FakeBannerStore) -> None:
        self._store = store
        self._pending_deletes: list[FakeBanner] = []

    async def __aenter__(self) -> "DummySession":
        return self

    async def __aexit__(self, exc_type, exc, traceback) -> bool:
        return False

    async def delete(self, record: FakeBanner) -> None:
        self._pending_deletes.append(record)

    async def commit(self) -> None:
        for record in self._pending_deletes:
            self._store.records.pop(record.id, None)
        self._pending_deletes.clear()


class DummySessionFactory:
    def __init__(self, store: FakeBannerStore) -> None:
        self._store = store

    def __call__(self) -> DummySession:
        return DummySession(self._store)


def build_chain() -> list[FakeBanner]:
    now = datetime.now(UTC)
    root = FakeBanner(
        id="root",
        image_key="banners/root.png",
        image_url="http://localhost:9000/banners/root.png",
        text="Root",
        style="minimalist",
        language="en",
        prompt="Root prompt",
        created_at=now,
        version_number=1,
    )
    v2 = FakeBanner(
        id="v2",
        image_key="banners/v2.png",
        image_url="http://localhost:9000/banners/v2.png",
        text="Edit v2",
        style="minimalist",
        language="en",
        prompt="Root prompt",
        created_at=now,
        parent_id="root",
        root_id="root",
        version_number=2,
        edit_prompt="Edit v2",
    )
    v3 = FakeBanner(
        id="v3",
        image_key="banners/v3.png",
        image_url="http://localhost:9000/banners/v3.png",
        text="Edit v3",
        style="minimalist",
        language="en",
        prompt="Root prompt",
        created_at=now,
        parent_id="v2",
        root_id="root",
        version_number=3,
        edit_prompt="Edit v3",
    )
    branch = FakeBanner(
        id="v2b",
        image_key="banners/v2b.png",
        image_url="http://localhost:9000/banners/v2b.png",
        text="Edit branch",
        style="minimalist",
        language="en",
        prompt="Root prompt",
        created_at=now,
        parent_id="root",
        root_id="root",
        version_number=4,
        edit_prompt="Branch edit",
    )
    return [root, v2, v3, branch]


def setup_client(monkeypatch) -> tuple[TestClient, FakeBannerStore, FakeObjectStore]:
    store = FakeBannerStore(build_chain())
    object_store = FakeObjectStore()
    session_factory = DummySessionFactory(store)

    async def noop_init_db() -> None:
        return

    monkeypatch.setattr(services, "store", store)
    monkeypatch.setattr(services, "object_store", object_store)
    monkeypatch.setattr(services, "async_session", session_factory)
    monkeypatch.setattr(services, "init_db", noop_init_db)

    client = TestClient(main_app.app)
    return client, store, object_store


def test_delete_root_auto_cascades(monkeypatch) -> None:
    client, store, object_store = setup_client(monkeypatch)

    with client:
        response = client.delete("/api/v1/banners/root")

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["scope"] == "chain"
    assert payload["deleted_count"] == 4
    assert set(payload["deleted_ids"]) == {"root", "v2", "v3", "v2b"}
    assert store.records == {}
    assert set(object_store.deleted_keys) == {
        "banners/root.png",
        "banners/v2.png",
        "banners/v3.png",
        "banners/v2b.png",
    }


def test_delete_edit_reparents_children(monkeypatch) -> None:
    client, store, object_store = setup_client(monkeypatch)

    with client:
        response = client.delete("/api/v1/banners/v2")

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["scope"] == "single"
    assert payload["deleted_ids"] == ["v2"]
    assert payload["reparented_ids"] == ["v3"]
    assert "v2" not in store.records
    assert store.records["v3"].parent_id == "root"
    assert set(store.records.keys()) == {"root", "v3", "v2b"}
    assert object_store.deleted_keys == ["banners/v2.png"]


def test_delete_descendants(monkeypatch) -> None:
    client, store, object_store = setup_client(monkeypatch)

    with client:
        response = client.delete("/api/v1/banners/v2?scope=descendants")

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["scope"] == "descendants"
    assert set(payload["deleted_ids"]) == {"v2", "v3"}
    assert set(store.records.keys()) == {"root", "v2b"}
    assert set(object_store.deleted_keys) == {"banners/v2.png", "banners/v3.png"}


def test_delete_root_single_rejected(monkeypatch) -> None:
    client, _store, _object_store = setup_client(monkeypatch)

    with client:
        response = client.delete("/api/v1/banners/root?scope=single")

    assert response.status_code == 400
