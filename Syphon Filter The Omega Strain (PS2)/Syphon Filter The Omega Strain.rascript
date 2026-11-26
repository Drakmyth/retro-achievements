// Syphon Filter: The Omega Strain
// #ID = 19121
// #MinimumVersion = 1.3.1

M_CARTHAGE1 = 0x00
M_CARTHAGE2 = 0x01
M_CARTHAGE3 = 0x02
M_ITALY = 0x03
M_BELARUS1 = 0x04
M_BELARUS2 = 0x05
M_KYRGYSTAN = 0x06
M_YEMEN1 = 0x07
M_YEMEN2 = 0x08
M_MINSK = 0x09
M_CHECHNYA = 0x0a
M_LORELEI = 0x0b
M_TOKYO = 0x0c
M_MYANMAR = 0x0d
M_ZURICH = 0x0e
M_MONTENEGRO = 0x0f
M_UKRAINE = 0x10
M_TRAINING = 0x11
M_ALL = [
    M_TRAINING,
    M_CARTHAGE1, M_CARTHAGE2, M_CARTHAGE3, M_ITALY,
    M_BELARUS1, M_BELARUS2, M_KYRGYSTAN,
    M_YEMEN1, M_YEMEN2, M_MINSK, M_CHECHNYA,
    M_LORELEI, M_TOKYO, M_MYANMAR, M_ZURICH, M_MONTENEGRO,
    M_UKRAINE
]
M_MULTIPLAYER = [
    M_CARTHAGE1, M_CARTHAGE2, M_CARTHAGE3,
    M_BELARUS1, M_BELARUS2,
    M_YEMEN2, M_TOKYO, M_MYANMAR, M_UKRAINE
]
M_NEED_TEAM = [
    M_CARTHAGE1, M_CARTHAGE3,
    M_BELARUS1, M_BELARUS2,
    M_YEMEN2, M_MYANMAR, M_UKRAINE
]
M_SOLO_TEAM = [
    M_CARTHAGE3, M_YEMEN2
]
M_BONUS = [
    M_ITALY, M_KYRGYSTAN, M_CHECHNYA, M_MONTENEGRO
]
M_HIDDEN_OBJ = [
    M_CARTHAGE2, M_BELARUS1, M_BELARUS2, M_KYRGYSTAN,
    M_YEMEN1, M_CHECHNYA, M_TOKYO, M_ZURICH, M_MONTENEGRO
]

TYPE_NORMAL = ""
TYPE_MISSABLE = "missable"
TYPE_PROGRESSION = "progression"
TYPE_WIN = "win_condition"

SCENE_LOADING_MENU = 0x01
SCENE_LOADING_MISSION = 0x0e
SCENE_IN_MISSION = 0x0f
SCENE_EQUIPMENT_SELECT = 0x12
SCENE_FADE_OUT = 0x13
SCENE_SUMMARY = 0x14

OBJ_INCOMPLETE = 0x00
OBJ_COMPLETE = 0x01
OBJ_FAILED = 0x02

IDX_SLUG = 0
IDX_PAR = 1
IDX_NAME = 2
IDX_TITLE_SLUG = 3
IDX_NUM_OBJS = 4

// mission: [slug, par, name, title_slug, num_objectives]
missions = {
    M_CARTHAGE1: ["CARTHAGE1", 11, "Carthage, Michigan: Quarantine Zone", "Carthage 1", 8],
    M_CARTHAGE2: ["CARTHAGE2", 8, "Carthage, Michigan: Warehouse District", "Carthage 2", 10],
    M_CARTHAGE3: ["CARTHAGE3", 5, "Carthage, Michigan: Carthage Mall", "Carthage 3", 5],
    M_ITALY: ["ITALY", 7, "Pescara, Italy: St. Cetteo Square", "Italy", 4],
    M_BELARUS1: ["BELARUS1", 18, "Mazyr, Belarus: Krivorozhstal Mill", "Belarus 1", 10],
    M_BELARUS2: ["BELARUS2", 15, "Mazyr, Belarus: Belaya Vezha", "Belarus 2", 12],
    M_KYRGYSTAN: ["KYRGSTAN", 13, "Tash, Kumyr, Kyrgystan: Saydahmat's Village", "Kyrgystan", 14],
    M_YEMEN1: ["YEMEN1", 18, "Sana'a, Yemen: Arms Bazaar", "Yemen 1", 13],
    M_YEMEN2: ["YEMEN2", 17, "Sana'a, Yemen: Taherir Palace", "Yemen 2", 7],
    M_MINSK: ["MINSK", 10, "Minsk, Belarus: International University", "Minsk", 12],
    M_CHECHNYA: ["CHECHNYA", 12, "Samashki, Chechnya: Ivankov's Home", "Chechnya", 12],
    M_LORELEI: ["LORELEI", 28, "North Atlantic: Lorelei Salvage Rig", "Lorelei", 16],
    M_TOKYO: ["TOKYO", 15, "Tokyo, Japan: Murakawa Tower", "Tokyo", 12],
    M_MYANMAR: ["MYANMAR", 20, "Taguang, Myanmar: Irawaddy Basin", "Myanmar", 14],
    M_ZURICH: ["ZURICH", 18, "Zurich, Switzerland: Niculescu Funds Tower", "Zurich", 13],
    M_MONTENEGRO: ["MNTNEGR", 10, "Budva, Montenegro: Niculescu's Villa Estate", "Montenegro", 5],
    M_UKRAINE: ["UKRAINE", 25, "Kiev, Ukraine: Chechen Terrorist Base", "Ukraine", 7],
    M_TRAINING: ["TRAINING", 3, "IPCA European Command: Training Center", "Training", 7],
}

RANK_R3 = 0x02
RANK_O9 = 0x0b
RANK_C6 = 0x11
RANK_T4 = 0x15

IDX_RANK_NUM = 0
IDX_RANK_NAME = 1

// rank: [rank_num, rank_name]
ranks = {
    RANK_R3: ["R3", "Intelligence Agent"],
    RANK_O9: ["O9", "Intelligence Analyst Specialist"],
    RANK_C6: ["C6", "Intelligence Operations Commander"],
    RANK_T4: ["T4", "Commander in Chief"]
}

RATING_KILLS = 0
RATING_KNIVES = 1
RATING_HEADSHOTS = 2
RATING_NON_LETHAL = 3
RATING_EXPLOSIVES = 4

IDX_RATING_TITLE = 0
TIER1 = 1
TIER2 = 2
TIER3 = 3
TIER4 = 4
IDX_PREFIX = 5
IDX_SUFFIX = 6
IDX_OFFSET = 7

// rating: [title, tier1, tier2, tier3, tier4, prefix, suffix]
ratings = {
    RATING_KILLS: ["Combat Specialist", 300, 600, 900, 1300, "Kill ", " targets", 0x08],
    RATING_KNIVES: ["Combat Knife Specialist", 50, 100, 250, 450, "Kill ", " targets with knives", 0x0c],
    RATING_HEADSHOTS: ["Combat Sharp Shooter", 200, 450, 750, 1100, "Kill ", " targets with headshots", 0x10],
    RATING_NON_LETHAL: ["Non-Lethal Force Specialist", 50, 100, 200, 350, "Use non-lethal force to take down ", " targets", 0x20],
    RATING_EXPLOSIVES: ["Tactical Explosives Specialist", 100, 200, 350, 500, "Kill ", " targets with explosives", 0x18]
}

tiers = ["", "Intermediate", "Advanced", "Expert", "Elite"]

AWARD_SRATINGS = 0
AWARD_COMMENDATIONS = 1
AWARD_MEDALS = 2

MEDAL_HOMELAND_SECURITY = 4

IDX_AWARD_NAME = 0
IDX_COUNT = 1
IDX_ARRAY_OFFSET = 2

// award_type: [name, count, array_offset]
awards = {
    AWARD_SRATINGS: ["Special Agency Ratings", 8, 0xab0],
    AWARD_COMMENDATIONS: ["Commendations", 8, 0xac0],
    AWARD_MEDALS: ["Medals", 15, 0xad0]
}

// mission: objective_index
solo_team_objs = {
    M_CARTHAGE3: 1,
    M_YEMEN2: 6
}

// mission: [...objective_indices]
hidden_objs = {
    M_CARTHAGE2: [7], // Mujari's recorder
    M_BELARUS1: [1], // Cow tissue sample
    M_BELARUS2: [8, 9], // Ivankov's papers; sewage sample
    M_KYRGYSTAN: [13, 14], // Yushchenko's papers; Zayed Al Dhahiri
    M_YEMEN1: [8, 9], // Thae-bok Jon's credentials; Fadhil's files
    M_CHECHNYA: [7], // Code from Ivankov's house
    M_TOKYO: [7, 9], // Surveillance tape; sample
    M_ZURICH: [9, 10], // ALA financial records; Birchim files
    M_MONTENEGRO: [4] // Niculescu's files on Mara Aramov
}

bonus_unlock_reqs = {
    M_ITALY: [M_CARTHAGE1, M_CARTHAGE2, M_CARTHAGE3],
    M_KYRGYSTAN: [M_BELARUS1, M_BELARUS2],
    M_CHECHNYA: [M_YEMEN1, M_YEMEN2, M_MINSK],
    M_MONTENEGRO: [M_LORELEI, M_TOKYO, M_MYANMAR, M_ZURICH]
}

TASER_IDLE = 0x00
TASER_EXTEND = 0x01
TASER_ATTACH = 0x02
TASER_RETRACT = 0x03

TASER_RELEASE = 0
TASER_INCAP = 1
TASER_KILL = 2

END_SUCCESS = 0x00
END_QUIT = 0x02
END_ERROR = 0x03

SLOT_SIDEARM = 0x00
SLOT_BACK = 0x02
SLOT_AUX = 0x03
SLOT_GRENADE = 0x04
SLOT_MELEE = 0x05
SLOT_HANDS = 0x06
SLOT_WEAPONS = [SLOT_SIDEARM, SLOT_BACK, SLOT_AUX, SLOT_GRENADE, SLOT_MELEE]

WEAPON_AIR_PISTOL = 0x20
WEAPON_DORMAGEN_GAS = 0x40
WEAPON_RIOT_SHOTGUN = 0x7a
WEAPON_RIOT_PISTOL = 0x7b
ZURICH_NON_LETHAL_WEAPONS = [WEAPON_AIR_PISTOL, WEAPON_DORMAGEN_GAS, WEAPON_RIOT_SHOTGUN, WEAPON_RIOT_PISTOL]

GOBJ_TOKYO_BEER_KEG = 0x1614cc
GOBJ_IMANI = 0x180809

player_mgr_ptr = dword(0x4ffc0c)
player_ptr = dword(player_mgr_ptr + 0x30)
player_index = dword(0x4ffd28)
player_stats_ptr = dword(0x4ffd18 + (player_index * 4))
mission_ptr = dword(0x4ffc2c)
mission_stats_ptr = dword(player_stats_ptr + 0xcc)
rank_object_ptr = dword(player_stats_ptr + 0xb50)
objective_mgr_ptr = dword(dword(dword(dword(dword(0x4ffb78) + 0x4) + 0x4) + 0x4) + 0x8)
omega_array_ptr = dword(dword(player_stats_ptr + 0xaf0) + 0x0c)
zeus_array_ptr = player_stats_ptr + 0xdc
objective_state_ptr = player_stats_ptr + 0x84
player_inventory_ptr = dword(player_ptr + 0x3524)
taser_mgr_ptr = dword(player_inventory_ptr + 0x00)
active_interaction_ptr = dword(player_ptr + 0x3474)
active_interaction_gobj_ptr = dword(active_interaction_ptr + 0xa8)
script_variable_registry_ptr = dword(0x554f18)
script_variable_array_ptr = dword(script_variable_registry_ptr + 0x08)
workers_dead_ptr = dword(dword(script_variable_array_ptr + 0x27c) + 0x0c)
workers_saved_ptr = dword(dword(script_variable_array_ptr + 0x280) + 0x0c)
beer_crouches_ptr = dword(dword(script_variable_array_ptr + 0x390) + 0x0c)
imani_in_end_box_ptr = dword(dword(script_variable_array_ptr + 0x254) + 0x0c)
leonov_done_riding_ptr = dword(dword(script_variable_array_ptr + 0x1b4) + 0x0c)
helicopter_fix_abort_ptr = dword(dword(script_variable_array_ptr + 0x4ec) + 0x0c)
helicopter_fixed_ptr = dword(dword(script_variable_array_ptr + 0x4f0) + 0x0c)
function game_mode() => byte(0x5721c8)
function current_scene() => byte(0x4ffba0)
function current_mission() => dword(0x494198)
function mission_end_state() => byte(0x4ffd15) + (byte(0x4ffd14) * 2) // No <<, so we have to + instead of |
function player_health() => float(player_ptr + 0x40)
function player_health_max() => dword(player_ptr + 0x3398)
function player_rank() => dword(rank_object_ptr + 0x4)
// Rank definitions persist; promotion changes the profile's pointer, not the record's index.
function previous_player_rank() => dword(prev(rank_object_ptr) + 0x4)
function player_rating(rating) => dword(player_stats_ptr + ratings[rating][IDX_OFFSET])
function player_best_solo_time(mission) => dword(mission_stats_ptr + (mission * 32))
function player_best_team_time(mission) => dword(mission_stats_ptr + (mission * 32) + 0x4)
function player_weapon_slot(slot) => dword(player_inventory_ptr + (slot * 0x10) + 0x8)
function player_selected_weapon() => player_weapon_slot(byte(player_inventory_ptr + 0x84))
function player_has_weapon(weapon) => __ornext(any_of(range(0, SLOT_MELEE), slot => player_weapon_slot(slot) == weapon))
function mission_collateral() => dword(player_stats_ptr + 0x6c)
function mission_deaths() => dword(player_stats_ptr + 0x70)
function mission_kills() => dword(player_stats_ptr + 0x50)
function mission_knives() => dword(player_stats_ptr + 0x54)
function mission_headshots() => dword(player_stats_ptr + 0x58)
function mission_non_lethal() => dword(player_stats_ptr + 0x68)
function mission_explosives() => dword(player_stats_ptr + 0x60)
function mission_shots() => dword(player_stats_ptr + 0x74)
function mission_hits() => dword(player_stats_ptr + 0x78)
function mission_marksmanship() => (dword(player_stats_ptr + 0x80) * 1.0) / (dword(player_stats_ptr + 0x7c) * 1.0)
function mission_efficiency() => (dword(player_stats_ptr + 0x78) * 1.0) / (dword(player_stats_ptr + 0x74) * 1.0)
function mission_timer() => float(mission_ptr + 0x6dc)
function global_timer_deadline() => float(mission_ptr + 0x6c4)
// Native qualification for recording an all-objectives completion time.
function mission_par_qualified() => byte(player_stats_ptr + 0xb71)
function mission_completion_time() => float(player_stats_ptr + 0xd4)
function active_interaction_gobj() => dword(active_interaction_gobj_ptr + 0x0c)
function taser_state() => byte(taser_mgr_ptr + 0x08)
function taser_target() => dword(taser_mgr_ptr + 0x2c)
function taser_past_incap_threshold() => byte(taser_mgr_ptr + 0xbd) == 0x01
function taser_past_kill_threshold() => byte(taser_mgr_ptr + 0xbc) == 0x01
function workers_dead() => float(workers_dead_ptr)
function workers_saved() => float(workers_saved_ptr)
function beer_crouches() => float(beer_crouches_ptr)
function carried_body_ptr() => dword(player_ptr + 0x3478)
function carried_body_id() => dword(player_ptr + 0x347c)
function carrying_imani() => carried_body_id() == GOBJ_IMANI
function imani_in_end_box() => dword(imani_in_end_box_ptr) == 1
function leonov_done_riding() => dword(leonov_done_riding_ptr)
function helicopter_fix_abort() => dword(helicopter_fix_abort_ptr)
function helicopter_fixed() => dword(helicopter_fixed_ptr)
function mission_solo_par(mission) {
    // Training doesn't have a defined solo par, so we make one up
    if (mission == M_TRAINING)
        return 180 // 3 Minutes

    return dword(mission_stats_ptr + (mission * 32) + 0x08)
}
function mission_team_par(mission) => dword(mission_stats_ptr + (mission * 32) + 0x0c)
function solo_objective_range(mission) {
    end_index = missions[mission][IDX_NUM_OBJS] - 1
    if (array_contains(M_NEED_TEAM, mission) && !array_contains(M_SOLO_TEAM, mission)) {
        end_index = end_index - 1
    }
    return range(0, end_index)
}
function objective_status(index) => byte(dword(objective_mgr_ptr + 0x130 + (index * 4)) + 0x24)
function objective_visible(index) => byte(dword(objective_mgr_ptr + 0x130 + (index * 4)) + 0x25)
function is_objective_failed(mission, index) {
    if (array_contains(M_SOLO_TEAM, mission) && index == solo_team_objs[mission]) {
        return always_false()
    }

    return objective_status(index) == 0x02
}
function is_under_par(mission) {
    return is_mission(mission) &&
           mission_timer() < mission_solo_par(mission) &&
           never(
               is_mission(mission) &&
               mission_timer() > mission_solo_par(mission)
           )
}
function zeus_file_count() => dword(player_stats_ptr + 0xd8)
function any_objectives_failed(mission) => any_of(solo_objective_range(mission), index => is_objective_failed(mission, index))
function is_scene(scene) => current_scene() == scene
function is_scene_any_of(scenes) => __ornext(any_of(scenes, scene => is_scene(scene)))
function is_mission(mission) => current_mission() == mission
function is_singleplayer() => game_mode() == 0x00
function is_multiplayer() => game_mode() == 0x01
function is_mission_end_state(state) => mission_end_state() == state
function num_complete_awards(award, indices=[]) {
    if (length(indices) == 0) {
        indices = range(0, awards[award][IDX_COUNT] - 1)
    }
    // Valid header states are 0, 1, and 2; either set bit contributes one award.
    count = 0
    for index in indices {
        addr = dword(player_stats_ptr + awards[award][IDX_ARRAY_OFFSET]) + (index * 20)
        count = count + bit0(addr) + bit1(addr)
    }
    return count
}
function medal_state(medal) => byte(dword(player_stats_ptr + awards[AWARD_MEDALS][IDX_ARRAY_OFFSET]) + (medal * 20))
// Integer division on omega_array_ptr bytes effectively treats 0x00 and 0x01 as 0x00, and 0x02 as 0x01
function num_complete_omega() => sum_of(range(0, 9), index => byte(omega_array_ptr + index) / 2)
function omega_complete() => byte(dword(player_stats_ptr + 0xaf0)) != 0
function on_mission_end() => is_scene(SCENE_FADE_OUT) && prev(is_scene(SCENE_IN_MISSION))
function on_par_qualified() => mission_par_qualified() == 0x01 && prev(mission_par_qualified()) == 0x00
function taser_has_target() => taser_target() != 0x00
function is_taser_state(state) => taser_state() == state
function is_taser_outcome(outcome) {
    if (outcome == TASER_RELEASE) return !taser_past_incap_threshold() && !taser_past_kill_threshold()
    if (outcome == TASER_INCAP) return taser_past_incap_threshold() && !taser_past_kill_threshold()
    if (outcome == TASER_KILL) return taser_past_incap_threshold() && taser_past_kill_threshold()
    return always_false()
}

function achievement_mission(mission, title, points, type=TYPE_PROGRESSION) {
    bonus = ""
    if (array_contains(M_BONUS, mission)) {
        bonus = " bonus"
    }

    achievement(
        title = title,
        description = "Complete the " + missions[mission][IDX_NAME] + bonus + " mission",
        points = points,
        type = type,
        trigger = is_mission(mission) &&
                  on_mission_end() &&
                  is_mission_end_state(END_SUCCESS)
    )    
}

function achievement_unlock_bonus(mission, title, points) {
    achievement(
        title = title,
        description = "Unlock the " + missions[mission][IDX_NAME] + " bonus mission",
        points = points,
        type = TYPE_NORMAL,
        trigger = is_scene(SCENE_IN_MISSION) &&
                  prev(is_scene(SCENE_IN_MISSION)) &&
                  player_index == prev(player_index) &&
                  player_stats_ptr == prev(player_stats_ptr) &&
                  mission_stats_ptr == prev(mission_stats_ptr) &&
                  all_of(bonus_unlock_reqs[mission], req =>
                      player_best_solo_time(req) != -1 &&
                      mission_solo_par(req) >= player_best_solo_time(req)
                  ) &&
                  any_of(bonus_unlock_reqs[mission], req =>
                      prev(player_best_solo_time(req)) == -1 ||
                      mission_solo_par(req) < prev(player_best_solo_time(req))
                  )
    )
}

function achievement_rank(rank, title, points, set=0) {
    rank_num = ranks[rank][IDX_RANK_NUM]
    rank_name = ranks[rank][IDX_RANK_NAME]
    
    or_higher = ""
    if (rank < RANK_T4) {
        or_higher = " or higher"
    }
    
    description = "Reach Rank " + rank_num + " - " + rank_name + or_higher

    earning_context = is_scene(SCENE_IN_MISSION) &&
                      prev(is_scene(SCENE_IN_MISSION)) &&
                      player_index == prev(player_index) &&
                      player_stats_ptr == prev(player_stats_ptr) &&
                      rank_object_ptr != 0 &&
                      prev(rank_object_ptr) != 0

    achievement(
        title = title,
        description = description,
        points = points,
        type = TYPE_NORMAL,
        set = set,
        trigger = earning_context &&
                  (
                      (player_rank() >= rank && previous_player_rank() < rank) ||
                      (
                          measured(player_rank() >= rank, when=
                              earning_context &&
                              player_rank() > previous_player_rank() && previous_player_rank() < rank
                          ) &&
                          trigger_when(always_false())
                      )
                  )
    )
}

function achievement_rating(rating, tier, points) {
    title = tiers[tier] + " " + ratings[rating][IDX_RATING_TITLE]
    description = ratings[rating][IDX_PREFIX] + ratings[rating][tier] + ratings[rating][IDX_SUFFIX]

    earning_context = is_scene(SCENE_IN_MISSION) &&
                      prev(is_scene(SCENE_IN_MISSION)) &&
                      player_index == prev(player_index) &&
                      player_stats_ptr == prev(player_stats_ptr)

    achievement(
        title = title,
        description = description,
        points = points,
        type = TYPE_NORMAL,
        trigger = earning_context &&
                  (
                      (
                          player_rating(rating) >= ratings[rating][tier] &&
                          prev(player_rating(rating)) < ratings[rating][tier]
                      ) ||
                      (
                          measured(player_rating(rating) >= ratings[rating][tier], when=
                              earning_context &&
                              player_rating(rating) > prev(player_rating(rating)) &&
                              prev(player_rating(rating)) < ratings[rating][tier]
                          ) &&
                          trigger_when(always_false())
                      )
                  )
    )
}

function achievement_award(award, title, points, indices=[], set=0) {
    count = awards[award][IDX_COUNT]
    description = "Earn all of the " + awards[award][IDX_AWARD_NAME]
    if (length(indices) != 0) {
        count = length(indices)
        if (award == AWARD_COMMENDATIONS) {
            description = "Earn all of the Agency Commendations"
        }
        description = description + " that can be completed solo"
    }

    // All three award categories share mission-end processing before fade-out.
    earning_context = is_scene(SCENE_IN_MISSION) &&
                      prev(is_scene(SCENE_IN_MISSION)) &&
                      player_index == prev(player_index) &&
                      player_stats_ptr == prev(player_stats_ptr) &&
                      dword(player_stats_ptr + awards[award][IDX_ARRAY_OFFSET]) ==
                          prev(dword(player_stats_ptr + awards[award][IDX_ARRAY_OFFSET]))

    achievement(
        title = title,
        description = description,
        points = points,
        type = TYPE_NORMAL,
        set = set,
        trigger = earning_context &&
                  (
                      (
                          num_complete_awards(award, indices) == count &&
                          prev(num_complete_awards(award, indices) < count)
                      ) ||
                      (
                          measured(num_complete_awards(award, indices) == count, when=
                              earning_context &&
                              num_complete_awards(award, indices) > prev(num_complete_awards(award, indices))
                          ) &&
                          trigger_when(always_false())
                      )
                  )
    )
}

function achievement_bythebook(mission, points) {
    obj_count = missions[mission][IDX_NUM_OBJS]
    solo_obj_count = obj_count
    
    obj_type = ""
    if (array_contains(M_NEED_TEAM, mission)) {
        obj_type = " non-team"
        solo_obj_count = obj_count - 1
    }
    
    game_mode = ""
    if (array_contains(M_MULTIPLAYER, mission)) {
        game_mode = " solo"
    }
    
    par = missions[mission][IDX_PAR]
    slug = missions[mission][IDX_SLUG]
    
    description = "Complete all " + solo_obj_count + obj_type + " objectives" + game_mode + " in " + slug + " in under " + par + ":00 with full health, no deaths, and no collateral damage"
    
    achievement(
        title = "By the Book: " + missions[mission][IDX_TITLE_SLUG],
        description = description,
        points = points,
        type = TYPE_NORMAL,
        trigger = is_mission(mission) &&
                  is_scene_any_of([SCENE_IN_MISSION, SCENE_FADE_OUT]) &&
                  trigger_when(on_par_qualified()) &&
                  is_mission_end_state(END_SUCCESS) &&
                  is_singleplayer() &&
                  is_under_par(mission) &&
                  player_health() == player_health_max() &&
                  mission_deaths() == 0 &&
                  mission_collateral() == 0 &&
                  !any_objectives_failed(mission)
    )
}

achievement_mission(M_TRAINING, "Prove Me Wrong", 3, TYPE_NORMAL)
achievement_mission(M_CARTHAGE1, "No One Dies on My Watch", 5)
achievement_mission(M_CARTHAGE2, "Innocents Die Every Day", 5)
achievement_mission(M_CARTHAGE3, "A Carthage Welcome", 5)
achievement_unlock_bonus(M_ITALY, "Stone's Trade", 10)
achievement_mission(M_ITALY, "Just Say Whack 'Em", 5, TYPE_NORMAL)
achievement_mission(M_BELARUS1, "A Nice Friendly Interview", 5)
achievement_mission(M_BELARUS2, "In for a Little Chop", 5)
achievement_unlock_bonus(M_KYRGYSTAN, "Lian's Gambit", 10)
achievement_mission(M_KYRGYSTAN, "More Than They Bargained For", 5, TYPE_NORMAL)
achievement_mission(M_YEMEN1, "Don't Trust the Infidels", 5)
achievement_mission(M_YEMEN2, "Play the Tourist!", 5)
achievement_mission(M_MINSK, "About Bloody Time", 5)
achievement_unlock_bonus(M_CHECHNYA, "Mujari's Conscience", 10)
achievement_mission(M_CHECHNYA, "A Limited Palette", 5, TYPE_NORMAL)
achievement_mission(M_LORELEI, "Might Get Rough", 5)
achievement_mission(M_TOKYO, "Shake and Bake", 5)
achievement_mission(M_MYANMAR, "A Coin Toss", 5)
achievement_mission(M_ZURICH, "Who Said Anything About Zurich?", 5)
achievement_unlock_bonus(M_MONTENEGRO, "Logan's Shadow", 10)
achievement_mission(M_MONTENEGRO, "One Last Gamble", 5, TYPE_NORMAL)
achievement_mission(M_UKRAINE, "For the Cause!", 25, TYPE_WIN)

achievement_rank(RANK_R3, "Star Recruit", 2)
achievement_rank(RANK_O9, "Officer's Club", 5)
achievement_rank(RANK_C6, "Command Performance", 10)

achievement_rating(RATING_KILLS, TIER1, 5)
achievement_rating(RATING_KILLS, TIER2, 5)
achievement_rating(RATING_KILLS, TIER3, 5)
achievement_rating(RATING_KILLS, TIER4, 10)
achievement_rating(RATING_KNIVES, TIER1, 5)
achievement_rating(RATING_KNIVES, TIER2, 5)
achievement_rating(RATING_KNIVES, TIER3, 5)
achievement_rating(RATING_KNIVES, TIER4, 10)
achievement_rating(RATING_HEADSHOTS, TIER1, 5)
achievement_rating(RATING_HEADSHOTS, TIER2, 5)
achievement_rating(RATING_HEADSHOTS, TIER3, 5)
achievement_rating(RATING_HEADSHOTS, TIER4, 10)
achievement_rating(RATING_NON_LETHAL, TIER1, 5)
achievement_rating(RATING_NON_LETHAL, TIER2, 5)
achievement_rating(RATING_NON_LETHAL, TIER3, 5)
achievement_rating(RATING_NON_LETHAL, TIER4, 10)
achievement_rating(RATING_EXPLOSIVES, TIER1, 5)
achievement_rating(RATING_EXPLOSIVES, TIER2, 5)
achievement_rating(RATING_EXPLOSIVES, TIER3, 5)
achievement_rating(RATING_EXPLOSIVES, TIER4, 10)

// Ordinary solo collections exclude team objectives, including the CARTHAGE3 SWAT rescue.
achievement_award(AWARD_SRATINGS, "Almost One of the Elite", 5, indices=[0, 2, 3, 6, 7])
achievement_award(AWARD_COMMENDATIONS, "Semi-Permanent Record", 5, indices=[3, 4, 5])
achievement_award(AWARD_MEDALS, "Not Quite Beyond the Call", 5, indices=[0, 2, 7, 9, 14])

function can_earn_cure() {
    return is_scene(SCENE_IN_MISSION) &&
           prev(is_scene(SCENE_IN_MISSION)) &&
           player_index == prev(player_index) &&
           player_stats_ptr == prev(player_stats_ptr) &&
           dword(player_stats_ptr + 0xaf0) == prev(dword(player_stats_ptr + 0xaf0)) &&
           omega_array_ptr == prev(omega_array_ptr)
}

function cure_was_incomplete() => prev(num_complete_omega() < 10) || !prev(omega_complete())

achievement(
    title = "The Cure Is Working",
    description = "Cure the Omega Strain",
    points = 25,
    type = TYPE_NORMAL,
    trigger = can_earn_cure() &&
              (
                  (
                      num_complete_omega() == 10 &&
                      omega_complete() &&
                      cure_was_incomplete()
                  ) ||
                  // Progress cannot unlock; header completion may follow the increase.
                  (
                      measured(num_complete_omega() == 10, when=
                          can_earn_cure() &&
                          num_complete_omega() > prev(num_complete_omega()),
                          format="percent"
                      ) &&
                      trigger_when(always_false())
                  )
              )
)

SOLO_ZEUS_MASKS = [0xc8755c3e, 0x001a5049, 0x280ec420, 0x4129204b, 0x5a81da50, 0x0c61c044]

function all_zeus_objectives_complete(base_addr_resolver, masks=[]) {
    // Fourth word includes LOR_SAVEWORKERS (ID 120) and LOR_SAMPLE (ID 126).
    if (length(masks) == 0) {
        masks = [0xc9755cbe, 0x801a5169, 0x2c4ec420, 0x4129204b, 0x5a81da50, 0x2c61c046]
    }

    complete = always_true()
    for offset in range(0, 5) {
        addr = objective_state_ptr + (0x04 * offset)
        complete = complete && base_addr_resolver(addr) & masks[offset] == masks[offset]
    }
    
    return complete
}

achievement(
    title = "Zeus Partially Declassified",
    description = "Unlock all of the Zeus Files that can be unlocked solo",
    points = 10,
    type = TYPE_NORMAL,
    trigger = is_scene(SCENE_IN_MISSION) &&
              prev(is_scene(SCENE_IN_MISSION)) &&
              player_index == prev(player_index) &&
              player_stats_ptr == prev(player_stats_ptr) &&
              dword(player_stats_ptr + 0xaf0) == prev(dword(player_stats_ptr + 0xaf0)) &&
              all_zeus_objectives_complete(dword, SOLO_ZEUS_MASKS) &&
              omega_complete() &&
              (
                  !all_zeus_objectives_complete(addr => prev(dword(addr)), SOLO_ZEUS_MASKS) ||
                  !prev(omega_complete())
              )
)

function no_failed_pinnacle_requirements() {
    return any_of(M_ALL, mission =>
        is_mission(mission) &&
        is_under_par(mission) &&
        mission_kills() >= 25 &&
        mission_knives() >= 5 &&
        mission_headshots() >= 5 &&
        mission_non_lethal() >= 5 &&
        mission_explosives() >= 5 &&
        mission_marksmanship() >= 0.5 &&
        mission_efficiency() >= 0.5 &&
        !any_objectives_failed(mission)
    )
}

achievement(
    title = "The Pinnacle Challenge",
    description = "Complete any mission solo under par with at least 25 kills including at least 5 knife kills, 5 headshots, 5 non-lethal takedowns, 5 explosives kills, and maintaining marksmanship and efficiency scores of at least 50%",
    points = 10,
    type = TYPE_NORMAL,
    trigger = is_scene_any_of([SCENE_IN_MISSION, SCENE_FADE_OUT]) &&
              trigger_when(on_par_qualified()) &&
              is_mission_end_state(END_SUCCESS) &&
              is_singleplayer() &&
              no_failed_pinnacle_requirements()
)

function on_objective_revealed(index) {
    return objective_visible(index) == 0x01 &&
           prev(objective_visible(index)) == 0x00
}

achievement(
    title = "Need to Know",
    description = "Discover a hidden objective",
    points = 1,
    type = TYPE_NORMAL,
    trigger = is_scene(SCENE_IN_MISSION) &&
              any_of(M_HIDDEN_OBJ, mission =>
                  is_mission(mission) &&
                  any_of(hidden_objs[mission], index =>
                      on_objective_revealed(index)
                  )
              )
)

achievement(
    title = "Know When to Let Go",
    description = "Incapacitate a target with a taser without killing them",
    points = 2,
    type = TYPE_NORMAL,
    trigger = is_scene(SCENE_IN_MISSION) &&
              taser_has_target() &&
              is_taser_outcome(TASER_INCAP) &&
              is_taser_state(TASER_RETRACT) &&
              prev(is_taser_state(TASER_ATTACH))
)

function all_weapon_slots_empty() => all_of(SLOT_WEAPONS, slot => player_weapon_slot(slot) == 0xffffffff)

achievement(
    title = "On-Site Procurement",
    description = "Complete any mission other than TRAINING solo under par with an empty initial loadout",
    points = 5,
    type = TYPE_NORMAL,
    trigger = never(!is_scene_any_of([SCENE_IN_MISSION, SCENE_FADE_OUT])) &&
              trigger_when(on_par_qualified()) &&
              is_mission_end_state(END_SUCCESS) &&
              is_singleplayer() &&
              once(
                  is_scene(SCENE_IN_MISSION) &&
                  prev(is_scene(SCENE_EQUIPMENT_SELECT)) &&
                  all_weapon_slots_empty()
              ) &&
              any_of(range(M_CARTHAGE1, M_UKRAINE), mission => is_under_par(mission))
)

achievement(
    title = "Team Objective?",
    description = "Rescue the SWAT officers in CARTHAGE3 while playing solo",
    points = 25,
    type = TYPE_NORMAL,
    trigger = is_scene(SCENE_IN_MISSION) &&
              is_mission(M_CARTHAGE3) &&
              is_singleplayer() &&
              trigger_when(objective_status(1) == OBJ_COMPLETE &&
              prev(objective_status(1)) == OBJ_INCOMPLETE) &&
              never(objective_status(1) == OBJ_FAILED)
)

achievement(
    title = "Nice and Quiet",
    description = "Kill all 16 targets and complete the mission in ITALY",
    points = 10,
    type = TYPE_NORMAL,
    trigger = is_mission(M_ITALY) &&
              is_scene_any_of([SCENE_IN_MISSION, SCENE_FADE_OUT]) &&
              trigger_when(on_mission_end()) &&
              is_mission_end_state(END_SUCCESS) &&
              measured(mission_kills() >= 16, when=
                  is_mission(M_ITALY) &&
                  is_scene_any_of([SCENE_IN_MISSION, SCENE_FADE_OUT])
              )
)

function workers_started_despawning() => workers_saved() > 0 && prev(workers_saved()) == 0

achievement(
    title = "All Aboard",
    description = "Take all 7 workers down the elevator together in BELARUS1",
    points = 5,
    type = TYPE_NORMAL,
    trigger = is_mission(M_BELARUS1) &&
              is_scene(SCENE_IN_MISSION) &&
              workers_dead() == 0 &&
              trigger_when(once(workers_started_despawning()) && workers_saved() >= 7) &&
              disable_when(
                  repeated(30, workers_saved() > 0 && workers_saved() < 7),
                  until = !is_mission(M_BELARUS1) || !is_scene(SCENE_IN_MISSION)
              )
)

achievement(
    title = "Keep to the Shadows",
    description = "Kill all 23 targets and complete the mission in KYRGSTAN",
    points = 10,
    type = TYPE_NORMAL,
    trigger = is_mission(M_KYRGYSTAN) &&
              is_scene_any_of([SCENE_IN_MISSION, SCENE_FADE_OUT]) &&
              trigger_when(on_mission_end()) &&
              is_mission_end_state(END_SUCCESS) &&
              measured(mission_kills() >= 23, when=
                  is_mission(M_KYRGYSTAN) &&
                  is_scene_any_of([SCENE_IN_MISSION, SCENE_FADE_OUT])
              )
)

achievement(
    title = "A Terrible Headache",
    description = "Complete CHECHNYA with all 25 targets incapacitated without using the Air Pistol",
    points = 10,
    type = TYPE_NORMAL,
    trigger = is_mission(M_CHECHNYA) &&
              is_scene_any_of([SCENE_IN_MISSION, SCENE_FADE_OUT]) &&
              // The progress-only alternate cannot unlock; it keeps Measured
              // from blocking the challenge indicator in the completion alternate.
              (
                  trigger_when(
                      on_mission_end() &&
                      is_mission_end_state(END_SUCCESS) &&
                      mission_non_lethal() >= 25
                  ) ||
                  (
                      measured(mission_non_lethal() >= 25, when=
                          is_mission(M_CHECHNYA) &&
                          is_scene_any_of([SCENE_IN_MISSION, SCENE_FADE_OUT]) &&
                          prev(is_scene(SCENE_IN_MISSION)) &&
                          player_index == prev(player_index) &&
                          player_stats_ptr == prev(player_stats_ptr) &&
                          mission_non_lethal() > prev(mission_non_lethal())
                      ) &&
                      trigger_when(always_false())
                  )
              ) &&
              disable_when(
                  is_scene(SCENE_IN_MISSION) &&
                  player_selected_weapon() == WEAPON_AIR_PISTOL &&
                  mission_hits() > prev(mission_hits()),
                  until = is_scene(SCENE_IN_MISSION) && mission_hits() == 0
              )
)

achievement(
    title = "Draft Intelligence",
    description = "Drink from the secret beer keg in TOKYO",
    points = 2,
    type = TYPE_NORMAL,
    trigger = is_mission(M_TOKYO) &&
              is_scene(SCENE_IN_MISSION) &&
              beer_crouches() >= 6.0 &&
              active_interaction_ptr != 0 &&
              prev(active_interaction_ptr) == 0 &&
              active_interaction_gobj() == GOBJ_TOKYO_BEER_KEG
)

achievement(
    title = "Handle With Care",
    description = "In MYANMAR, carry Imani's body from the crash site to the boat without dropping her while playing solo",
    points = 10,
    type = TYPE_NORMAL,
    trigger = is_mission(M_MYANMAR) &&
              is_singleplayer() &&
              is_scene(SCENE_IN_MISSION) &&
              never(!is_mission(M_MYANMAR) || !is_scene(SCENE_IN_MISSION)) &&
              trigger_when(carried_body_ptr() != 0 && carrying_imani() && imani_in_end_box()) &&
              disable_when(
                  once(carrying_imani()) && !carrying_imani(),
                  until = !is_mission(M_MYANMAR) || !is_scene(SCENE_IN_MISSION)
              )
)

achievement(
    title = "Non-Lethal Assets",
    description = "Collect all 4 ranged non-lethal weapons in ZURICH without bringing any of them in your initial loadout",
    points = 5,
    type = TYPE_NORMAL,
    trigger = is_mission(M_ZURICH) &&
              never(!is_scene(SCENE_IN_MISSION)) &&
              measured(tally(4,
                  once(player_has_weapon(WEAPON_AIR_PISTOL)),
                  once(player_has_weapon(WEAPON_DORMAGEN_GAS)),
                  once(player_has_weapon(WEAPON_RIOT_SHOTGUN)),
                  once(player_has_weapon(WEAPON_RIOT_PISTOL))
              ), when = once(
                  is_mission(M_ZURICH) &&
                  is_scene(SCENE_IN_MISSION) &&
                  prev(is_scene(SCENE_EQUIPMENT_SELECT)) &&
                  all_of(ZURICH_NON_LETHAL_WEAPONS, weapon => !player_has_weapon(weapon))
              ))
)

achievement(
    title = "All Bets Are Off",
    description = "Complete MNTNEGR while maintaining stealth, firing no more than 16 shots, and killing every target with a headshot",
    points = 10,
    type = TYPE_NORMAL,
    trigger = is_mission(M_MONTENEGRO) &&
              is_scene_any_of([SCENE_IN_MISSION, SCENE_FADE_OUT]) &&
              objective_status(0) != OBJ_FAILED &&
              mission_shots() <= 16 &&
              mission_kills() == mission_headshots() &&
              trigger_when(
                  on_mission_end() &&
                  is_mission_end_state(END_SUCCESS) &&
                  mission_kills() >= 16 &&
                  mission_headshots() >= 16
              )
)

achievement(
    title = "A Surprise for Leonov",
    description = "Interrupt Leonov's chopper escape in UKRAINE",
    points = 5,
    type = TYPE_NORMAL,
    trigger = is_mission(M_UKRAINE) &&
              is_scene(SCENE_IN_MISSION) &&
              objective_status(1) == OBJ_COMPLETE &&
              leonov_done_riding() == 1 &&
              helicopter_fix_abort() == 1 &&
              prev(helicopter_fix_abort()) == 0 &&
              helicopter_fixed() == 0
)

achievement_bythebook(M_TRAINING, 5)
achievement_bythebook(M_CARTHAGE1, 10)
achievement_bythebook(M_CARTHAGE2, 10)
achievement_bythebook(M_CARTHAGE3, 10)
achievement_bythebook(M_ITALY, 10)
achievement_bythebook(M_BELARUS1, 10)
achievement_bythebook(M_BELARUS2, 10)
achievement_bythebook(M_KYRGYSTAN, 10)
achievement_bythebook(M_YEMEN1, 10)
achievement_bythebook(M_YEMEN2, 10)
achievement_bythebook(M_MINSK, 10)
achievement_bythebook(M_CHECHNYA, 10)
achievement_bythebook(M_LORELEI, 10)
achievement_bythebook(M_TOKYO, 10)
achievement_bythebook(M_MYANMAR, 10)
achievement_bythebook(M_ZURICH, 10)
achievement_bythebook(M_MONTENEGRO, 10)
achievement_bythebook(M_UKRAINE, 10)

// Solo mission leaderboards
function mission_location(mission) {
    name = missions[mission][IDX_NAME]
    for index in range(0, length(name) - 1) {
        if (substring(name, index, 1) == ":") {
            location = substring(name, index + 2)
            if (mission == M_TRAINING) {
                location = "IPCA " + location
            }
            return location
        }
    }
    return name
}

function leaderboard_solo_mission(mission) {
    qualifying_finish = is_mission(mission) &&
                        is_scene_any_of([SCENE_IN_MISSION, SCENE_FADE_OUT]) &&
                        is_singleplayer() &&
                        player_index == prev(player_index) &&
                        player_stats_ptr == prev(player_stats_ptr) &&
                        on_par_qualified() &&
                        mission_completion_time() >= 0

    leaderboard(
        title = "Solo Mission Time: " + mission_location(mission),
        description = "Complete all solo objectives in " + missions[mission][IDX_NAME] + " and finish as quickly as possible. No par-time limit.",
        start = qualifying_finish,
        cancel = always_false(),
        submit = qualifying_finish,
        // The game converts this captured time to whole seconds for its best-time record.
        value = mission_completion_time(),
        format = "SECS",
        lower_is_better = true
    )
}

for mission in M_ALL {
    leaderboard_solo_mission(mission)
}

// Countdown events: remaining seconds to one decimal place, higher is better.
leaderboard(
    title = "Solo Time Remaining: Water Supply Contamination",
    description = "Stop all three ALA from contaminating the water supply in Carthage's Warehouse District while playing solo. Time remaining in seconds, to one decimal place.",
    start = is_mission(M_CARTHAGE2) &&
            is_scene(SCENE_IN_MISSION) &&
            is_singleplayer() &&
            mission_ptr == prev(mission_ptr) &&
            objective_status(0) == OBJ_COMPLETE &&
            prev(objective_status(0)) == OBJ_INCOMPLETE &&
            prev(global_timer_deadline()) > mission_timer(),
    cancel = always_false(),
    submit = always_true(),
    // Success clears the deadline. Preserve it, but use the current completion clock.
    value = (prev(global_timer_deadline()) - mission_timer()) * 10,
    format = "FIXED1",
    lower_is_better = false
)

leaderboard(
    title = "Solo Time Remaining: Shooting Gallery",
    description = "Shoot all targets in Training's advanced shooting gallery while playing solo. Time remaining in seconds, to one decimal place.",
    start = is_mission(M_TRAINING) &&
            is_scene(SCENE_IN_MISSION) &&
            is_singleplayer() &&
            mission_ptr == prev(mission_ptr) &&
            objective_status(5) == OBJ_COMPLETE &&
            prev(objective_status(5)) == OBJ_INCOMPLETE &&
            prev(global_timer_deadline()) > 0,
    cancel = always_false(),
    submit = always_true(),
    // Native failure checking allows a short grace period beyond the displayed countdown.
    value = max_of([0, (prev(global_timer_deadline()) - mission_timer()) * 10]),
    format = "FIXED1",
    lower_is_better = false
)

leaderboard(
    title = "Solo Time Remaining: Security Room Guards",
    description = "Eliminate all security room guards in Taherir Palace while playing solo. Time remaining in seconds, to one decimal place.",
    start = is_mission(M_YEMEN2) &&
            is_scene(SCENE_IN_MISSION) &&
            is_singleplayer() &&
            mission_ptr == prev(mission_ptr) &&
            objective_status(0) == OBJ_COMPLETE &&
            prev(objective_status(0)) == OBJ_INCOMPLETE &&
            prev(global_timer_deadline()) > mission_timer(),
    cancel = always_false(),
    submit = always_true(),
    value = (prev(global_timer_deadline()) - mission_timer()) * 10,
    format = "FIXED1",
    lower_is_better = false
)

leaderboard(
    title = "Solo Time Remaining: Mainframe Access",
    description = "Access the mainframe computer and plant the virus in Zurich while playing solo. Time remaining in seconds, to one decimal place.",
    start = is_mission(M_ZURICH) &&
            is_scene(SCENE_IN_MISSION) &&
            is_singleplayer() &&
            mission_ptr == prev(mission_ptr) &&
            objective_status(0) == OBJ_COMPLETE &&
            prev(objective_status(0)) == OBJ_INCOMPLETE &&
            prev(global_timer_deadline()) > mission_timer(),
    cancel = always_false(),
    submit = always_true(),
    value = (prev(global_timer_deadline()) - mission_timer()) * 10,
    format = "FIXED1",
    lower_is_better = false
)

// Multiplayer set
// Leave unconfigured until RetroAchievements assigns the subset its own game ID.
// Zero disables this set's generation; Base achievements remain available for testing.
MULTIPLAYER_GAME_ID = 0
if (MULTIPLAYER_GAME_ID != 0) {
    multiplayer_set = achievement_set("Multiplayer", type="SPECIALTY", game_id=MULTIPLAYER_GAME_ID)

    achievement_rank(RANK_T4, "Top Brass", 5, set=multiplayer_set)
    achievement_award(AWARD_SRATINGS, "One of the Elite", 5, set=multiplayer_set)
    achievement_award(AWARD_COMMENDATIONS, "Permanent Record", 5, set=multiplayer_set)
    achievement_award(AWARD_MEDALS, "Beyond the Call", 5, set=multiplayer_set)

    achievement(
        title = "Zeus Declassified",
        description = "Unlock all the Zeus Files",
        points = 5,
        type = TYPE_NORMAL,
        set = multiplayer_set,
        trigger = is_scene(SCENE_IN_MISSION) &&
                  prev(is_scene(SCENE_IN_MISSION)) &&
                  player_index == prev(player_index) &&
                  player_stats_ptr == prev(player_stats_ptr) &&
                  dword(player_stats_ptr + 0xad0) == prev(dword(player_stats_ptr + 0xad0)) &&
                  dword(player_stats_ptr + 0xaf0) == prev(dword(player_stats_ptr + 0xaf0)) &&
                  all_zeus_objectives_complete(dword) &&
                  medal_state(MEDAL_HOMELAND_SECURITY) != 0 &&
                  omega_complete() &&
                  (
                      !all_zeus_objectives_complete(addr => prev(dword(addr))) ||
                      prev(medal_state(MEDAL_HOMELAND_SECURITY)) == 0 ||
                      !prev(omega_complete())
                  )
    )
}

RPMissions = {
    M_CARTHAGE1: "Carthage: Quarantine Zone",
    M_CARTHAGE2: "Carthage: Warehouse District",
    M_CARTHAGE3: "Carthage Mall",
    M_ITALY: "St. Cetteo Square",
    M_BELARUS1: "Krivorozhstal Mill",
    M_BELARUS2: "Belaya Vezha",
    M_KYRGYSTAN: "Saydahmat's Village",
    M_YEMEN1: "Sana'a Arms Bazaar",
    M_YEMEN2: "Taherir Palace",
    M_MINSK: "Minsk International University",
    M_CHECHNYA: "Ivankov's Home",
    M_LORELEI: "Lorelei Salvage Rig",
    M_TOKYO: "Murakawa Tower",
    M_MYANMAR: "Irawaddy Basin",
    M_ZURICH: "Niculescu Funds Tower",
    M_MONTENEGRO: "Niculescu's Villa Estate",
    M_UKRAINE: "Chechen Terrorist Base",
    M_TRAINING: "IPCA Training Center"
}

rp_mission = rich_presence_lookup("Mission", current_mission(), RPMissions, fallback="an unknown mission")
rp_rank = rich_presence_lookup("Rank", player_rank(), {
    0: "R1", 1: "R2", 2: "R3",
    3: "O1", 4: "O2", 5: "O3", 6: "O4", 7: "O5", 8: "O6", 9: "O7", 10: "O8", 11: "O9",
    12: "C1", 13: "C2", 14: "C3", 15: "C4", 16: "C5", 17: "C6",
    18: "T1", 19: "T2", 20: "T3", 21: "T4"
})
rp_modes = {0: "👤", 1: "👥"}
rp_game_mode = rich_presence_lookup("Mode", game_mode(), rp_modes)

// Front-end choices precede the gameplay mode update. The choice alone is not a validity flag.
rp_frontend_mode = byte(dword(0x4ffc04) + 0x30)
rp_menu_mode = rich_presence_lookup("MenuMode", rp_frontend_mode, rp_modes)
rp_menu_class = dword(dword(dword(dword(0x571fb0) + 0x2c) + 0x8))

// Headquarters is the default, not an enumeration of its categories or detail viewers.
// These screens precede mode selection or are shared with that flow.
rp_no_mode_menus = [
    ["TitleScreen", 0x4dd0a0],
    ["AgentCreate", 0x4dd1b0],
    ["AgentSave", 0x4dd3a0],
    ["AgentLoad", 0x4dd400],
    ["GameOptions", 0x4dd580],
    ["OnlineOfflineSelect", 0x4dd6b0],
    ["AgentModify", 0x4de920]
]
rp_rank_valid = player_index < 4 && player_stats_ptr != 0 && rank_object_ptr != 0 && player_rank() <= RANK_T4
// The native summary exit enters menu loading and records 0x14 as the previous scene.
// This is the game's previous-scene byte, not the previous frame's scene.
rp_returning = is_scene(SCENE_SUMMARY) ||
               (is_scene(SCENE_LOADING_MENU) && byte(0x4ffba1) == SCENE_SUMMARY)

// Explicit pre-selection exceptions must win over the headquarters default.
rp_no_mode = (is_scene(0x02) && __ornext(any_of(rp_no_mode_menus, menu => rp_menu_class == menu[1]))) ||
             (is_scene(SCENE_LOADING_MENU) && !rp_returning)
rich_presence_conditional_display(rp_no_mode, "At IPCA Headquarters")

// Activity overrides precede the headquarters default, each with its own mode source.
for context in [
    [is_scene_any_of([SCENE_LOADING_MISSION, SCENE_EQUIPMENT_SELECT]) && game_mode() <= 1, "Preparing for {0}", rp_game_mode],
    [is_scene_any_of([SCENE_IN_MISSION, SCENE_FADE_OUT]) && game_mode() <= 1, "On assignment at {0}", rp_game_mode],
    [rp_returning && game_mode() <= 1, "Returning from {0}", rp_game_mode],
    [dword(0x4ffc04) != 0 && rp_frontend_mode <= 1, "At IPCA Headquarters", rp_menu_mode]
] {
    rich_presence_conditional_display(context[0] && rp_rank_valid, context[1] + " • {1} • Rank {2}", rp_mission, context[2], rp_rank)
    rich_presence_conditional_display(context[0], context[1] + " • {1}", rp_mission, context[2])
}
rich_presence_display("At IPCA Headquarters")