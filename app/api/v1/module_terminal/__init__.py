from fastapi import APIRouter

from .controller import (
    TerminalAdminRouter,
    TerminalAuthRouter,
    TerminalFileRouter,
    TerminalProfileRouter,
)

terminal_router = APIRouter(prefix="/terminal")

terminal_router.include_router(TerminalAuthRouter)
terminal_router.include_router(TerminalProfileRouter)
terminal_router.include_router(TerminalFileRouter)
terminal_router.include_router(TerminalAdminRouter)
