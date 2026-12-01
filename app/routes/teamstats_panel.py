from fastapi import APIRouter, Depends, HTTPException, Query

from app.database import (
    fetch_player_match_ids_in_matches,
    fetch_team_match_results_date_range,
    fetch_team_player_ids,
    get_db,
)
from app.routes.playerstats_panel import (
    get_split_round_ids_from_match_ids,
    get_stats,
    parse_date_range,
)
from app.utils.stats import combine_team_stats

router = APIRouter()


def get_team_match_results(cursor, date_range, team_id, map_id=None):
    if date_range is None:
        start_date, end_date = "1000-01-01", "9999-12-31"
    else:
        start_date, end_date = date_range
    return fetch_team_match_results_date_range(
        cursor, start_date, team_id, map_id, end_date
    )


def get_team_player_ids(cursor, team_id):
    return fetch_team_player_ids(cursor, team_id)


def get_player_team_stats(cursor, team_match_ids, player_id):
    """Stats for one roster player, restricted to team matches they played.

    Returns (terrorist_stats, counter_terrorist_stats, player_match_ids).
    """
    player_match_ids = (
        fetch_player_match_ids_in_matches(cursor, player_id, team_match_ids)
        if team_match_ids
        else []
    )
    if not player_match_ids:
        return (
            get_stats(cursor, [], player_id),
            get_stats(cursor, [], player_id),
            [],
        )

    t_round_ids, ct_round_ids = get_split_round_ids_from_match_ids(
        cursor, player_match_ids, player_id
    )
    return (
        get_stats(cursor, t_round_ids, player_id),
        get_stats(cursor, ct_round_ids, player_id),
        player_match_ids,
    )


@router.get("/teamstats_panel")
def teamstats_panel(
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
        matches_won = sum(1 for result in results if result["Result"] == "Win")

        t_all_stats = []
        ct_all_stats = []
        for player_id in player_ids:
            t_stats, ct_stats, _ = get_player_team_stats(
                cursor, team_match_ids, player_id
            )
            t_all_stats.append(t_stats)
            ct_all_stats.append(ct_stats)

        return {
            "TeamID": team_id,
            "Overall": combine_team_stats(t_all_stats + ct_all_stats),
            "Terrorist": combine_team_stats(t_all_stats),
            "CounterTerrorist": combine_team_stats(ct_all_stats),
            "MatchesPlayed": len(team_match_ids),
            "MatchesWon": matches_won,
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
