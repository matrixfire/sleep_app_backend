from __future__ import annotations # MEANS: Don't rush to check the type name, wait until you've read the whole file first.

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app import crud
from app.models import AudioAsset, Content
from app.schemas import AudioCreate, AudioListResponse, AudioOut, AudioUpdate, UserWithPerms

PERM_AUDIO_READ = "audio:read"
PERM_AUDIO_CREATE = "audio:create"
PERM_AUDIO_UPDATE = "audio:update"
PERM_AUDIO_DELETE = "audio:delete"


def _ensure_permission(user: UserWithPerms, perm_code: str) -> None:
    """Raise a 403 error if the current user lacks the given permission code."""
    if perm_code not in user.permissions:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Missing permission: {perm_code}",
        )


class AudioService:
    """Service layer for admin audio CRUD with RBAC checks.

    Internally backed by the new Content/AudioAsset tables, but still returns the legacy AudioOut shape.
    """

    def __init__(self, db: Session, current_user: UserWithPerms):
        self.db = db
        self.current_user = current_user

    def list_audios(
        self,
        page: int,
        size: int,
        category: str | None = None,
        scene_tags: str | None = None,
    ) -> AudioListResponse:
        """Return a paginated list of audios after verifying read permission."""
        _ensure_permission(self.current_user, PERM_AUDIO_READ)
        total, items = crud.list_audios(
            self.db, page=page, size=size, category=category, scene_tags=scene_tags
        )
        return AudioListResponse(
            total=total,
            items=[AudioOut.model_validate(obj) for obj in items],
        )

    def create_audio(self, data: AudioCreate) -> AudioOut:
        """Create a new audio resource after verifying create permission."""
        _ensure_permission(self.current_user, PERM_AUDIO_CREATE)

        def _map_type(cat: str | None) -> str:
            c = (cat or "sound").lower().strip()
            if c == "sound":
                return "SOUND"
            if c == "meditation":
                return "MEDITATION"
            if c == "sleep":
                return "SLEEP"
            return "SOUND"

        audio_url = str(data.audio_url)
        asset = AudioAsset(
            url=audio_url,
            duration_seconds=data.duration,
            format=audio_url.rsplit(".", 1)[-1].lower()[:20] if "." in audio_url else None,
            file_size=None,
        )
        meta = {
            "scene_tags": data.scene_tags,
            "cover_url": str(data.cover_url) if data.cover_url is not None else None,
        }
        content = Content(
            series_id=None,
            type=_map_type(data.category),
            title=data.title,
            audio_asset_id=0,  # filled in CRUD
            metadata=meta,
        )
        content = crud.create_audio(self.db, content=content, asset=asset)
        # Reuse list projection logic by returning a dict validated into AudioOut
        return AudioOut.model_validate(
            {
                "id": content.id,
                "title": content.title,
                "category": (data.category or "sound"),
                "scene_tags": data.scene_tags,
                "cover_url": meta.get("cover_url"),
                "audio_url": audio_url,
                "duration": data.duration,
            }
        )

    def update_audio(self, audio_id: int, data: AudioUpdate) -> AudioOut:
        """Update an existing audio resource after verifying update permission."""
        _ensure_permission(self.current_user, PERM_AUDIO_UPDATE)
        content = crud.get_audio(self.db, audio_id=audio_id)
        if not content:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audio not found")
        asset = self.db.get(AudioAsset, content.audio_asset_id)
        if asset is None:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Audio asset missing")

        if data.title is not None:
            content.title = data.title
        if data.category is not None:
            # keep existing mapping if unknown
            cat = data.category.lower().strip()
            if cat == "sound":
                content.type = "SOUND"
            elif cat == "meditation":
                content.type = "MEDITATION"
            elif cat == "sleep":
                content.type = "SLEEP"
        meta = content.meta or {}
        if data.scene_tags is not None:
            meta["scene_tags"] = data.scene_tags
        if data.cover_url is not None:
            meta["cover_url"] = str(data.cover_url)
        content.meta = meta
        if data.audio_url is not None:
            asset.url = str(data.audio_url)
            asset.format = asset.url.rsplit(".", 1)[-1].lower()[:20] if "." in asset.url else None
        if data.duration is not None:
            asset.duration_seconds = data.duration

        content = crud.update_audio(self.db, content=content, asset=asset)

        # Project back to legacy shape
        return AudioOut.model_validate(
            {
                "id": content.id,
                "title": content.title,
                "category": data.category or ("sound" if content.type == "SOUND" else "meditation" if content.type == "MEDITATION" else "sleep"),
                "scene_tags": meta.get("scene_tags"),
                "cover_url": meta.get("cover_url"),
                "audio_url": asset.url,
                "duration": asset.duration_seconds,
            }
        )

    def delete_audio(self, audio_id: int) -> None:
        """Delete an audio resource after verifying delete permission."""
        _ensure_permission(self.current_user, PERM_AUDIO_DELETE)
        content = crud.get_audio(self.db, audio_id=audio_id)
        if not content:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audio not found")
        asset = self.db.get(AudioAsset, content.audio_asset_id)
        if asset is None:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Audio asset missing")
        crud.delete_audio(self.db, content=content, asset=asset)


    def delete_audio_(self, audio_id: int) -> None:
        """Delete an audio resource after verifying delete permission AND ownership."""
        
        # STEP 1: The "Bouncer" check. Does the user have the general ability to delete?
        _ensure_permission(self.current_user, PERM_AUDIO_DELETE)

        # STEP 2: Get the specific data row (the audio file).
        obj = crud.get_audio(self.db, audio_id=audio_id)
        if not obj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audio not found")

        # --- THIS IS THE NEW, FINE-GRAINED CHECK (The "Floor Manager") ---
        
        # Check if the current user is a SUPER_ADMIN. They can bypass ownership checks.
        is_super_admin = any(role.role_code == "SUPER_ADMIN" for role in self.current_user.roles)

        # If the user is NOT the uploader AND they are NOT a super admin...
        if obj.uploader_id != self.current_user.id and not is_super_admin:
            # ...then deny access.
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to delete audio you did not upload.",
            )
        
        # --- END OF FINE-GRAINED CHECK ---

        # STEP 3: If all checks pass, proceed with the deletion.
        crud.delete_audio(self.db, obj)


'''
The current MVP implements coarse permissions. Fine-grained is the next step and fits naturally in the service layer.”

STILL coarse-grained


'''