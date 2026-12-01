from fastapi import APIRouter
from .match_panel import router as match_router
from .matches_panel import router as matches_router
from .player_panel import router as player_router
from .playerelo_panel import router as playerelo_router
from .players_panel import router as players_router
from .playerstats_panel import router as playerstats_router
from .playerweapons_panel import router as playerweapons_router
from .playerhitgroups_panel import router as playerhitgroups_router
from .team_panel import router as team_router
from .teamelo_panel import router as teamelo_router
from .teamplayers_panel import router as teamplayers_router
from .teamstats_panel import router as teamstats_router
from .teamweapons_panel import router as teamweapons_router
from .teamhitgroups_panel import router as teamhitgroups_router
from .upload_match import router as upload_match_router
from .upload_player import router as upload_player_router
from .download_demo import router as download_demo_router

router = APIRouter()

router.include_router(players_router)
router.include_router(player_router)
router.include_router(matches_router)
router.include_router(match_router)
router.include_router(playerstats_router)
router.include_router(playerweapons_router)
router.include_router(playerhitgroups_router)
router.include_router(playerelo_router)
router.include_router(team_router)
router.include_router(teamelo_router)
router.include_router(teamplayers_router)
router.include_router(teamstats_router)
router.include_router(teamweapons_router)
router.include_router(teamhitgroups_router)
router.include_router(upload_match_router)
router.include_router(upload_player_router)
router.include_router(download_demo_router)
