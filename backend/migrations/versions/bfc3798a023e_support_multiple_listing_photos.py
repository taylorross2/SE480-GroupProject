"""Support multiple listing photos

Revision ID: bfc3798a023e
Revises: fe103f75647e
Create Date: 2026-11-30 18:57:13.804846

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'bfc3798a023e'
down_revision: Union[str, Sequence[str], None] = 'fe103f75647e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    connection = op.get_bind()

    missing_photos = connection.execute(
        sa.text(
            "SELECT id FROM listings "
            "WHERE photo_filename IS NULL "
            "OR trim(photo_filename) = '' "
            "ORDER BY id LIMIT 10"
        )
    ).scalars().all()

    if missing_photos:
        raise RuntimeError(
            "These existing listings have no photo: "
            f"{missing_photos}. Using the old backend, "
            "add a photo to each or deliberately delete "
            "unwanted test listings, then retry. "
            "This migration will not delete them for you."
        )

    op.create_table(
        "listing_photos",
        sa.Column(
            "id",
            sa.Integer(),
            nullable=False,
        ),
        sa.Column(
            "listing_id",
            sa.Integer(),
            nullable=False,
        ),
        sa.Column(
            "filename",
            sa.String(length=100),
            nullable=False,
        ),
        sa.Column(
            "position",
            sa.Integer(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "position >= 0",
            name="ck_listing_photos_position_nonnegative",
        ),
        sa.ForeignKeyConstraint(
            ["listing_id"],
            ["listings.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("filename"),
        sa.UniqueConstraint(
            "listing_id",
            "position",
            name="uq_listing_photos_position",
        ),
    )

    op.create_index(
        "ix_listing_photos_listing_id",
        "listing_photos",
        ["listing_id"],
    )

    # Preserve existing photo references.
    # The image files themselves stay in their current folder.
    connection.execute(
        sa.text(
            "INSERT INTO listing_photos "
            "(listing_id, filename, position) "
            "SELECT id, photo_filename, 0 FROM listings"
        )
    )

    op.drop_column(
        "listings",
        "photo_filename",
    )


def downgrade() -> None:
    connection = op.get_bind()

    multiple_photos = connection.execute(
        sa.text(
            "SELECT listing_id FROM listing_photos "
            "GROUP BY listing_id "
            "HAVING count(*) > 1 "
            "LIMIT 1"
        )
    ).first()

    if multiple_photos is not None:
        raise RuntimeError(
            "Cannot downgrade without losing photo references: "
            "a listing has multiple photos. Keep this migration, "
            "or deliberately reduce each listing to one photo "
            "before downgrading."
        )

    op.add_column(
        "listings",
        sa.Column(
            "photo_filename",
            sa.String(length=100),
            nullable=True,
        ),
    )

    connection.execute(
        sa.text(
            "UPDATE listings SET photo_filename = "
            "(SELECT filename FROM listing_photos "
            "WHERE listing_photos.listing_id = listings.id)"
        )
    )

    op.drop_index(
        "ix_listing_photos_listing_id",
        table_name="listing_photos",
    )

    op.drop_table("listing_photos")
