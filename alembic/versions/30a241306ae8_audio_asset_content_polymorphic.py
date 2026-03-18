"""audio_asset_content_polymorphic

Revision ID: 30a241306ae8
Revises: 97f4ae6652d8
Create Date: 2026-03-18 16:56:32.024301

"""
from __future__ import annotations

import json
from typing import Any, Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '30a241306ae8'
down_revision: Union[str, None] = '97f4ae6652d8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()
    inspector = sa.inspect(conn)
    tables = inspector.get_table_names()

    # ---- New tables: audio_asset / content_series / content / user_content_session ----
    if "audio_asset" not in tables:
        op.create_table(
            "audio_asset",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("url", sa.String(length=255), nullable=False),
            sa.Column("duration_seconds", sa.Integer(), nullable=True),
            sa.Column("format", sa.String(length=20), nullable=True),
            sa.Column("file_size", sa.Integer(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.PrimaryKeyConstraint("id"),
        )

    if "content_series" not in tables:
        op.create_table(
            "content_series",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("type", sa.String(length=20), nullable=False),  # SOUND | MEDITATION | SLEEP
            sa.Column("title", sa.String(length=100), nullable=False),
            sa.Column("description", sa.Text(), nullable=True),
            sa.Column("cover_url", sa.String(length=255), nullable=True),
            sa.Column("total_episodes", sa.Integer(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_content_series_type", "content_series", ["type"], unique=False)

    if "content" not in tables:
        op.create_table(
            "content",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("series_id", sa.Integer(), nullable=True),
            sa.Column("type", sa.String(length=20), nullable=False),  # SOUND | MEDITATION | SLEEP
            sa.Column("title", sa.String(length=100), nullable=False),
            sa.Column("audio_asset_id", sa.Integer(), nullable=False),
            sa.Column("metadata", sa.JSON(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.ForeignKeyConstraint(["series_id"], ["content_series.id"], ondelete="SET NULL"),
            sa.ForeignKeyConstraint(["audio_asset_id"], ["audio_asset.id"], ondelete="CASCADE"),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_content_type", "content", ["type"], unique=False)
        op.create_index("ix_content_series_id", "content", ["series_id"], unique=False)
        op.create_index("ix_content_audio_asset_id", "content", ["audio_asset_id"], unique=False)

    if "user_content_session" not in tables:
        op.create_table(
            "user_content_session",
            sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
            sa.Column("user_id", sa.BigInteger(), nullable=False),
            sa.Column("content_id", sa.Integer(), nullable=False),
            sa.Column("started_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.Column("ended_at", sa.DateTime(), nullable=True),
            sa.Column("progress_seconds", sa.Integer(), nullable=True),
            sa.Column("status", sa.SmallInteger(), nullable=False, server_default="0"),
            sa.ForeignKeyConstraint(["user_id"], ["app_user.id"], ondelete="CASCADE"),
            sa.ForeignKeyConstraint(["content_id"], ["content.id"], ondelete="CASCADE"),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_user_content_session_user_id", "user_content_session", ["user_id"], unique=False)
        op.create_index("ix_user_content_session_content_id", "user_content_session", ["content_id"], unique=False)

    # ---- Alter existing user_activity_record for sleep module ----
    if "user_activity_record" in tables:
        cols = [c["name"] for c in inspector.get_columns("user_activity_record")]
        if "target_wake_time" not in cols:
            op.add_column("user_activity_record", sa.Column("target_wake_time", sa.DateTime(), nullable=True))
        if "content_id" not in cols:
            op.add_column("user_activity_record", sa.Column("content_id", sa.Integer(), nullable=True))
            op.create_index("ix_user_activity_record_content_id", "user_activity_record", ["content_id"], unique=False)
            op.create_foreign_key(
                "fk_user_activity_record_content_id",
                "user_activity_record",
                "content",
                ["content_id"],
                ["id"],
                ondelete="SET NULL",
            )

    # ---- Backfill: mirror audio_resource -> audio_asset + content (only if content empty) ----
    if "audio_resource" in tables:
        try:
            content_count = conn.execute(sa.text("SELECT COUNT(*) FROM content")).scalar_one()
        except Exception:
            content_count = 0
        if int(content_count or 0) == 0:
            rows = conn.execute(
                sa.text(
                    "SELECT id, title, category, scene_tags, cover_url, audio_url, duration "
                    "FROM audio_resource ORDER BY id ASC"
                )
            ).mappings().all()

            def _infer_format(url: str | None) -> str | None:
                if not url:
                    return None
                lowered = url.lower()
                if "." not in lowered:
                    return None
                ext = lowered.rsplit(".", 1)[-1]
                return ext[:20] if ext else None

            def _map_type(category: str | None) -> str:
                c = (category or "").lower().strip()
                if c == "sound":
                    return "SOUND"
                if c == "meditation":
                    return "MEDITATION"
                if c == "sleep":
                    return "SLEEP"
                return "SOUND"

            for r in rows:
                url = r.get("audio_url")
                duration = r.get("duration")
                content_type = _map_type(r.get("category"))
                meta: dict[str, Any] = {
                    "legacy": {"audio_resource_id": r.get("id")},
                    "scene_tags": r.get("scene_tags"),
                    "cover_url": r.get("cover_url"),
                }
                if content_type == "SOUND":
                    meta.setdefault("loopable", True)
                    meta.setdefault("mixable", True)
                else:
                    meta.setdefault("loopable", False)
                    meta.setdefault("mixable", False)

                res = conn.execute(
                    sa.text(
                        "INSERT INTO audio_asset (url, duration_seconds, format, file_size) "
                        "VALUES (:url, :duration_seconds, :format, :file_size)"
                    ),
                    {
                        "url": url,
                        "duration_seconds": duration,
                        "format": _infer_format(url),
                        "file_size": None,
                    },
                )
                # SQLAlchemy doesn't always return lastrowid for all MySQL drivers; fetch it
                asset_id = getattr(res, "lastrowid", None)
                if not asset_id:
                    asset_id = conn.execute(sa.text("SELECT LAST_INSERT_ID()")).scalar_one()

                conn.execute(
                    sa.text(
                        "INSERT INTO content (series_id, type, title, audio_asset_id, metadata) "
                        "VALUES (NULL, :type, :title, :audio_asset_id, :metadata)"
                    ),
                    {
                        "type": content_type,
                        "title": r.get("title") or f"Content_{r.get('id')}",
                        "audio_asset_id": int(asset_id),
                        "metadata": json.dumps(meta, ensure_ascii=False),
                    },
                )


def downgrade() -> None:
    conn = op.get_bind()
    inspector = sa.inspect(conn)
    tables = inspector.get_table_names()

    if "user_activity_record" in tables:
        cols = [c["name"] for c in inspector.get_columns("user_activity_record")]
        if "content_id" in cols:
            try:
                op.drop_constraint("fk_user_activity_record_content_id", "user_activity_record", type_="foreignkey")
            except Exception:
                pass
            try:
                op.drop_index("ix_user_activity_record_content_id", table_name="user_activity_record")
            except Exception:
                pass
            op.drop_column("user_activity_record", "content_id")
        if "target_wake_time" in cols:
            op.drop_column("user_activity_record", "target_wake_time")

    # Drop new tables (reverse order)
    if "user_content_session" in tables:
        op.drop_index("ix_user_content_session_content_id", table_name="user_content_session")
        op.drop_index("ix_user_content_session_user_id", table_name="user_content_session")
        op.drop_table("user_content_session")
    if "content" in tables:
        op.drop_index("ix_content_audio_asset_id", table_name="content")
        op.drop_index("ix_content_series_id", table_name="content")
        op.drop_index("ix_content_type", table_name="content")
        op.drop_table("content")
    if "content_series" in tables:
        op.drop_index("ix_content_series_type", table_name="content_series")
        op.drop_table("content_series")
    if "audio_asset" in tables:
        op.drop_table("audio_asset")
