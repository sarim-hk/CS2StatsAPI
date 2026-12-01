from fastapi import APIRouter, Depends, HTTPException, Query

from app.database import fetch_team_players_info, get_db
from app.routes.playerstats_panel import parse_date_range
from app.routes.teamstats_panel import (
    get_player_team_stats,
    get_team_match_results,
)
from app.utils.stats import combine_player_stats

router = APIRouter()


@router.get("/teamplayers_panel")
def teamplayers_panel(
    team_id=Query(...),
    map_id=None,
    range_filter=Query(None, alias="range"),
    db=Depends(get_db),
):
    date_range = parse_date_range(range_filter)

    cursor = db.cursor(dictionary=True)
    try:
        players = fetch_team_players_info(db, team_id)
        if not players:
            raise HTTPException(status_code=404, detail="Team not found.")

        results = get_team_match_results(cursor, date_range, team_id, map_id)
        team_match_ids = list(dict.fromkeys(result["MatchID"] for result in results))
        result_by_match = {result["MatchID"]: result["Result"] for result in results}

        team_players = []
        for player in players:
            t_stats, ct_stats, player_match_ids = get_player_team_stats(
                cursor, team_match_ids, player["PlayerID"]
            )
            combined_stats = combine_player_stats(t_stats, ct_stats)

            player_id = str(player["PlayerID"])
            combined_stats["PlayerID"] = player_id
            t_stats["PlayerID"] = player_id
            ct_stats["PlayerID"] = player_id

            player["PlayerID"] = player_id
            player["Overall"] = combined_stats
            player["Terrorist"] = t_stats
            player["CounterTerrorist"] = ct_stats
            player["MatchesPlayed"] = len(player_match_ids)
            player["MatchesWon"] = sum(
                1
                for match_id in player_match_ids
                if result_by_match.get(match_id) == "Win"
            )
            player["MatchIDs"] = player_match_ids

            team_players.append(player)

        return team_players

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500, detail="An internal server error occurred."
        ) from e

    finally:
        cursor.close()
