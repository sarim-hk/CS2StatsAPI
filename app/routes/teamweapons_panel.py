from fastapi import APIRouter, Depends, HTTPException, Query

from app.database import (
    fetch_player_match_ids_in_matches,
    fetch_player_weapon_kills,
    get_db,
)
from app.routes.playerstats_panel import parse_date_range
from app.routes.teamstats_panel import (
    get_team_match_results,
    get_team_player_ids,
)

router = APIRouter()


@router.get("/teamweapons_panel")
def teamweapons_panel(
    team_id=Query(...),
    map_id=None,
    range_filter=Query(None, alias="range"),
    db=Depends(get_db),
):
    date_range = parse_date_range(range_filter)

    cursor = db.cursor(dictionary=True)
    try:
        player_ids = get_team_player_ids(cursor, team_id)
        if not player_ids:
            raise HTTPException(status_code=404, detail="Team not found.")

        results = get_team_match_results(cursor, date_range, team_id, map_id)
        team_match_ids = list(dict.fromkeys(result["MatchID"] for result in results))

        weapon_kills = {}
        for player_id in player_ids:
            player_match_ids = fetch_player_match_ids_in_matches(
                cursor, player_id, team_match_ids
            )
            for row in fetch_player_weapon_kills(db, player_id, player_match_ids):
                weapon_kills[row["Weapon"]] = (
                    weapon_kills.get(row["Weapon"], 0) + row["Kills"]
                )

        return {
            "TeamID": team_id,
            "Weapons": [
                {"Weapon": weapon, "Kills": kills}
                for weapon, kills in sorted(
                    weapon_kills.items(), key=lambda item: (-item[1], item[0])
                )
            ],
            "MatchIDs": team_match_ids,
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500, detail="An internal server error occurred."
        ) from e

    finally:
        cursor.close()
