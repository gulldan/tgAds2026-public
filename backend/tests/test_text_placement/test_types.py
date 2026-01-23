"""Tests for text_placement.types module."""

from __future__ import annotations

import pytest

from app.text_placement.types import Rect, RectFloat, SafeArea, TextAlignment, TextStyle, TextVerticalAlignment


class TestRect:
    """Tests for Rect dataclass."""

    def test_rect_creation(self):
        """Test basic rect creation."""
        rect = Rect(10, 20, 100, 50)
        assert rect.x == 10
        assert rect.y == 20
        assert rect.width == 100
        assert rect.height == 50

    def test_rect_x2_y2(self):
        """Test x2 and y2 properties."""
        rect = Rect(10, 20, 100, 50)
        assert rect.x2 == 110
        assert rect.y2 == 70

    def test_rect_area(self):
        """Test area calculation."""
        rect = Rect(0, 0, 100, 50)
        assert rect.area == 5000

    def test_rect_center(self):
        """Test center calculation."""
        rect = Rect(0, 0, 100, 50)
        assert rect.center == (50, 25)

        rect2 = Rect(10, 20, 100, 50)
        assert rect2.center == (60, 45)

    def test_rect_intersection_overlap(self):
        """Test intersection when rects overlap."""
        rect1 = Rect(0, 0, 100, 100)
        rect2 = Rect(50, 50, 100, 100)

        intersection = rect1.intersection(rect2)
        assert intersection is not None
        assert intersection.x == 50
        assert intersection.y == 50
        assert intersection.width == 50
        assert intersection.height == 50

    def test_rect_intersection_no_overlap(self):
        """Test intersection when rects don't overlap."""
        rect1 = Rect(0, 0, 50, 50)
        rect2 = Rect(100, 100, 50, 50)

        intersection = rect1.intersection(rect2)
        assert intersection is None

    def test_rect_expand(self):
        """Test expand functionality."""
        rect = Rect(50, 50, 100, 100)
        expanded = rect.expand(10)

        assert expanded.x == 40
        assert expanded.y == 40
        assert expanded.width == 120
        assert expanded.height == 120

    def test_rect_expand_clamps_to_zero(self):
        """Test expand doesn't go below 0."""
        rect = Rect(5, 5, 100, 100)
        expanded = rect.expand(10)

        assert expanded.x == 0
        assert expanded.y == 0

    def test_rect_scale(self):
        """Test scale functionality."""
        rect = Rect(100, 100, 200, 100)
        scaled = rect.scale(0.5, 0.5)

        assert scaled.x == 50
        assert scaled.y == 50
        assert scaled.width == 100
        assert scaled.height == 50

    def test_rect_to_slice(self):
        """Test to_slice for numpy indexing."""
        rect = Rect(10, 20, 100, 50)
        y_slice, x_slice = rect.to_slice()

        assert y_slice == slice(20, 70)
        assert x_slice == slice(10, 110)

    def test_rect_clamp(self):
        """Test clamping to bounds."""
        rect = Rect(-10, -10, 200, 200)
        clamped = rect.clamp(100, 100)

        assert clamped.x == 0
        assert clamped.y == 0
        assert clamped.width == 100
        assert clamped.height == 100

    def test_rect_immutable(self):
        """Test that Rect is immutable (frozen)."""
        rect = Rect(10, 20, 100, 50)
        with pytest.raises(AttributeError):
            rect.x = 5  # type: ignore[misc]


class TestRectFloat:
    """Tests for RectFloat dataclass."""

    def test_to_rect(self):
        """Test conversion to pixel Rect."""
        rect_float = RectFloat(0.1, 0.2, 0.5, 0.3)
        rect = rect_float.to_rect(1000, 500)

        assert rect.x == 100
        assert rect.y == 100
        assert rect.width == 500
        assert rect.height == 150


class TestSafeArea:
    """Tests for SafeArea dataclass."""

    def test_default_values(self):
        """Test default safe area margins."""
        safe = SafeArea()
        assert safe.left == 0.05
        assert safe.right == 0.05
        assert safe.top == 0.05
        assert safe.bottom == 0.05

    def test_to_rect(self):
        """Test conversion to Rect."""
        safe = SafeArea(left=0.1, right=0.1, top=0.05, bottom=0.05)
        rect = safe.to_rect(1000, 500)

        assert rect.x == 100
        assert rect.y == 25
        assert rect.width == 800
        assert rect.height == 450


class TestTextStyle:
    """Tests for TextStyle dataclass."""

    def test_default_values(self):
        """Test default text style values."""
        style = TextStyle()
        assert style.font_family == "Montserrat-Black"  # Bold modern display font
        assert style.font_size == 0  # 0 = auto-size based on rect
        assert style.font_weight == 900  # black
        assert style.color == (255, 255, 255, 255)
        assert style.alignment == TextAlignment.LEFT
        assert style.vertical_alignment == TextVerticalAlignment.MIDDLE
        assert style.max_lines == 2
        assert style.stroke_width == 4.0  # Thicker stroke for impact

    def test_custom_values(self):
        """Test custom text style values."""
        style = TextStyle(
            font_family="Roboto",
            font_size=72,
            color=(0, 0, 0, 255),
            alignment=TextAlignment.CENTER,
            vertical_alignment=TextVerticalAlignment.MIDDLE,
        )
        assert style.font_family == "Roboto"
        assert style.font_size == 72
        assert style.color == (0, 0, 0, 255)
        assert style.alignment == TextAlignment.CENTER
        assert style.vertical_alignment == TextVerticalAlignment.MIDDLE


class TestTextAlignment:
    """Tests for TextAlignment enum."""

    def test_alignment_values(self):
        """Test alignment enum values."""
        assert TextAlignment.LEFT.value == "left"
        assert TextAlignment.CENTER.value == "center"
        assert TextAlignment.RIGHT.value == "right"


class TestTextVerticalAlignment:
    """Tests for TextVerticalAlignment enum."""

    def test_vertical_alignment_values(self):
        """Test vertical alignment enum values."""
        assert TextVerticalAlignment.TOP.value == "top"
        assert TextVerticalAlignment.MIDDLE.value == "middle"
        assert TextVerticalAlignment.BOTTOM.value == "bottom"
