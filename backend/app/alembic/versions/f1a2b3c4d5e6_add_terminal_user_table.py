"""add terminal_user table for module_terminal

Revision ID: f1a2b3c4d5e6
Revises: 9c7064bd5963
Create Date: 2026-03-28

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f1a2b3c4d5e6"
down_revision: Union[str, None] = "9c7064bd5963"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "terminal_user",
        sa.Column("openid", sa.String(length=64), nullable=False, comment="微信 openid"),
        sa.Column("unionid", sa.String(length=64), nullable=True, comment="微信 unionid"),
        sa.Column("nickname", sa.String(length=64), nullable=True, comment="昵称"),
        sa.Column("avatar_url", sa.String(length=512), nullable=True, comment="头像 URL"),
        sa.Column(
            "gender",
            sa.String(length=10),
            nullable=False,
            server_default="0",
            comment="性别 0未知 1男 2女",
        ),
        sa.Column("birthday", sa.Date(), nullable=True, comment="生日"),
        sa.Column("phone", sa.String(length=20), nullable=True, comment="手机号（预留）"),
        sa.Column("last_login", sa.DateTime(), nullable=True, comment="最近登录时间"),
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False, comment="主键ID"),
        sa.Column("uuid", sa.String(length=64), nullable=False, comment="UUID全局唯一标识"),
        sa.Column("status", sa.String(length=10), nullable=False, comment="是否启用(0:启用 1:禁用)"),
        sa.Column("description", sa.Text(), nullable=True, comment="备注/描述"),
        sa.Column("created_time", sa.DateTime(), nullable=False, comment="创建时间"),
        sa.Column("updated_time", sa.DateTime(), nullable=False, comment="更新时间"),
        sa.PrimaryKeyConstraint("id"),
        comment="终端用户表",
    )
    op.create_index(op.f("ix_terminal_user_id"), "terminal_user", ["id"], unique=False)
    op.create_index(op.f("ix_terminal_user_openid"), "terminal_user", ["openid"], unique=True)
    op.create_index(op.f("ix_terminal_user_status"), "terminal_user", ["status"], unique=False)
    op.create_index(op.f("ix_terminal_user_uuid"), "terminal_user", ["uuid"], unique=True)
    op.create_index(op.f("ix_terminal_user_unionid"), "terminal_user", ["unionid"], unique=False)
    op.create_index(
        op.f("ix_terminal_user_created_time"), "terminal_user", ["created_time"], unique=False
    )
    op.create_index(
        op.f("ix_terminal_user_updated_time"), "terminal_user", ["updated_time"], unique=False
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_terminal_user_updated_time"), table_name="terminal_user")
    op.drop_index(op.f("ix_terminal_user_created_time"), table_name="terminal_user")
    op.drop_index(op.f("ix_terminal_user_unionid"), table_name="terminal_user")
    op.drop_index(op.f("ix_terminal_user_uuid"), table_name="terminal_user")
    op.drop_index(op.f("ix_terminal_user_status"), table_name="terminal_user")
    op.drop_index(op.f("ix_terminal_user_openid"), table_name="terminal_user")
    op.drop_index(op.f("ix_terminal_user_id"), table_name="terminal_user")
    op.drop_table("terminal_user")
