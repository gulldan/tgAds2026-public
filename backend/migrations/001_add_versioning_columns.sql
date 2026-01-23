-- Migration: Add versioning columns to banners table
-- Run this against your PostgreSQL database to add the new versioning fields

-- Add parent_id column (nullable, references banners.id)
ALTER TABLE banners
ADD COLUMN IF NOT EXISTS parent_id VARCHAR(32) REFERENCES banners(id) ON DELETE SET NULL;

-- Add root_id column (nullable, references banners.id)
ALTER TABLE banners
ADD COLUMN IF NOT EXISTS root_id VARCHAR(32) REFERENCES banners(id) ON DELETE SET NULL;

-- Add version_number column (default 1 for existing records)
ALTER TABLE banners
ADD COLUMN IF NOT EXISTS version_number INTEGER DEFAULT 1 NOT NULL;

-- Add edit_prompt column (nullable text)
ALTER TABLE banners
ADD COLUMN IF NOT EXISTS edit_prompt TEXT;

-- Create indexes for faster lookups
CREATE INDEX IF NOT EXISTS ix_banners_parent_id ON banners(parent_id);
CREATE INDEX IF NOT EXISTS ix_banners_root_id ON banners(root_id);
