# sets35.py — MS35 environment sets (for the shot framework)

File: `/tmp/claude-0/s/085304137031/scratchpad/ms35/sets35.py` (Blender 5.2 bpy, CPU; also imports fine in 4.2).
Look = approved STYLE53 world (`v52/world.py`, textures `v52/assets/blk4`) + our own extra pixel art in
`ms35/assets/blk35` (made by `ms35/mk35assets.py`: amber crystal, bookshelf, furnace, rail decal, mud, leaf cover,
scratch/arrow marks, footprints, burn ring, MISSING posters Mo/Kai/brother (faded), REWARD poster, photo of the two
brothers, Kai's amber drawings, net sign, compass face + lid). `world.py` is NOT edited: sets35 wraps `W.BLK4` at
import time (looks in blk35 first, then blk4) and adds block types `amber, bookshelf, furnace, mud, wool_red, wool_grey`.

Units: 1 block = 1 m, ground top z = 0, Steve 1.8 m. Rig yaw: front = (sin yaw, −cos yaw) (`yaw_to(a, b)` helper).

## Usage
```python
import sys; sys.path.insert(0, "/tmp/claude-0/s/085304137031/scratchpad/ms35")
import sets35 as S35
from core import reset
reset()
I = S35.village(origin=(0, 0, 0))          # build one set per scene (each set is huge)
S35.apply_weather(I, "default")            # or "none" | "drizzle" | "rain" | "storm" | "fog"
cam = S35.make_cam(I, "A1_board_push")     # static camera from a suggested cam (animate your own)
I["marks"]["board_front"], I["facing"]["board_front"]
I["solids"]                                # AABBs ((x0,y0,z0),(x1,y1,z1)) world coords, voxels z>=0 merged + prop boxes
S35.is_free(I, (x, y, z), r=0.3)           # camera-safe test (voxels incl. ground/water + prop boxes)
S35.check_path(I, [(x, y, 0), ...])        # returns blocked points for a walk lane (r 0.28, h 1.8)
```
Every set function returns a dict `I`:
| key | content |
|---|---|
| `marks` | name → (x, y, z) character/prop spots, z = floor height (seat marks z = seat top 0.54) |
| `facing` | name → suggested yaw (deg) for a mark |
| `paths` | name → [(x, y, z) …] walk/run lanes, all checked free at build time |
| `cams` | name → dict(loc, look, lens, roll, note) — checked never inside/touching voxels (auto-nudged toward the look point if needed, note says so) |
| `lights` | base light rig objects (sky is the world; moon/sun, cold fills, practicals). Weather hooks add `_rain`, `_fog`, `_flash` |
| `props` | toggle/animate: posters, shutters (hinge empties: rotate Z), lanterns (dict obj/light/mat: key `mat` emission + `light.data.energy`), compass, carts, front walls (hide for cutaway) |
| `solids` / `walkable` | collision AABBs / solid-but-walk-on AABBs (dark_forest log bridge) |
| `vox` | the `world.Vox` (cell lookup in local coords) · `weather` defaults + areas · `qc` build warnings (all empty now) |
| `root` | empty `SET_<name>` at `origin`; every set object is parented to it |

Weather hooks: `add_rain(I, intensity, center, size, fall=(f0,f1))` (+`rain_fall` seamless falling loop),
`add_fog(I, density, rgb, ground=True)`, `add_lightning(I, frames=None|[f..], energy)` (frames → CONSTANT double-flicker keys
on a big cold area light + bolt visibility; None → lit now), `make_wet(I)` (glossy dark wet blocks), `apply_weather(I, kind)`.
Rain/fog default to the set's action area (`I["weather"]["rain_center"/"fog_center"]`) — pass `center=` to follow a shot.

Props (reusable): `compass_prop(name, d=0.15, open_lid=0.0, cord=True)` → dict(root, needle, lid, face, cord); lies flat face +z;
rotate `needle.rotation_euler.z` (0 = red tip +y), `lid.rotation_euler.x` (0 closed, −1.9 open: inside shows the two-brothers drawing).
`amber_lantern(name, hang_loc, scale, emit, light, chain)` (AMBER = danger/lure, own material each), `white_lamp(name, base_loc)`
(WHITE = protection), `minecart(name, loc, yaw, tilt)`, `eyes_pair(name, pos, yaw)` (white eyes, own material), `fireflies()`,
`poster_quad()`, `hinge()`. Characters: use `h35.actor` / your rig as before (sets contain no characters).

Stills: `python sets35.py -- SET OUT_RAW.png 1280 720 24 [CAM]` (adds scale figures from `STILLS`, applies default weather),
grade `python3 ../v52/h35post2.py RAW OUT EXPOSURE`; helper `ms35/render_still.sh SET "" EXPOSURE`. Rendered stills:
`ms35/sets/<set>.jpg` (raw = `<set>_raw.png`). Mark/cam index with coordinates: `ms35/sets35_index.json` (`dump_marks.py`).
CPU cost at 1280x720 24spp: 1–4 min per still (fog volumes are the main cost).

## Sets
| function | storyboard | default weather | what is in it |
|---|---|---|---|
| `village()` | A1 | drizzle (+wet, thin fog) | grey dawn village; street north to the forest gate; notice board (posters `poster_mo`, `poster_kai`, hidden `poster_reward`); Grandpa's porch + chair + `shutter` hinge + candle; Kai's house (room with amber drawings seen through window, cam `A1_kai_window`); Mo's, Steve's houses; boarded windows; well; fence + gate; Kai's camera in the mud; dense spruce forest + far mountain |
| `steve_interior()` | A1 018–019, E 154–155 | none | Steve's room 9x7, 4 high; faded MISSING poster of the brother + framed `photo` (removable); 2x2 window to the forest + sill (`sill_lamp`, `sill_compass` marks; `white_lamp` prop hidden, for the ending); bookshelves, bed, table + candle; `front_wall` separate (cutaway) |
| `dark_forest()` | A2 | rain | winding trail, giant 2x2 oaks + spruces; 5 trunks with the scratched mark (eyes + crossed lantern); footprints + burned rings; firefly bushes (`fireflies`); rivals' pit (1 m deep, `pit_cover` prop) + net sign; black stream with `log_bridge` (walkable); far warm hut window |
| `wick_hut()` | A3 | rain | moss-roof hut in a clearing; interior 7x6, 4 high: stove + chimney, table, `music_box`, shelf with jars + `mo_button`, 9 `ceiling_lanterns`, `table_lantern`, `gift_lantern`; bare back wall (`shadow_wall`); `front_wall` separate; loose `shutter` hinge |
| `fog_forest()` | A4 | fog | open misty meadow, boulders, dead trees, edge forest; ridge with a big dead tree "arms out" (`ridge_tree`, `ridge_eyes`); `amber_lure`, `eyes`, `net_shovel`, square `moon_disc` |
| `mine_entrance()` | A5 | storm (rain + lightning) | cliff, 7-wide/5-high tunnel with dark-oak frame + supports, rails from the meadow deep inside, broken `minecart`, unlit `frame_lantern`, `compass_on_rails` (compass prop placed at `compass_rails`) |
| `mine_tunnels()` | B1 | none (black) | main tunnel 7x5 (clear 5x4 between supports, water gutter), junction, right tunnel (eyes), collapsed dead end, left tunnel (arrow mark, flooded knee-deep dip with Fuse's `monocle`, 10 amber `wall_lanterns`), stepped slope −8 m (`cart_ride` path), broken track end, sand pile, amber cavern glow; carts `cart_main`, `cart_slope`, `cart_end` |
| `amber_cavern()` | B2, C, D | none (amber haze) | huge dome, entrance tunnel, 6 seat stones `seat_mo/brick/fuse/kai/steve/empty` (+`moth_*` anchors above), stone platform with the huge `altar_lantern`, amber crystal clusters, Rocky's hiding boulder, ceiling crack with storm light |
| `forest_edge_end()` | E | fog | the SAME village layout at night: `herobrine_stop` at the last tree by the gate, Steve's north window with the `white_lamp` facing the forest, Grandpa's lit `grandpa_lantern` on the porch, warm doorways (Kai, Mo), end-card hill camera |

## Marks and cameras (see sets35_index.json for coordinates)
- village: board_front, grandpa_window, grandpa_porch, grandpa_door, kai_door, kai_window_peek, mo_door, steve_door, steve_window, boarding_house, kai_camera, gate, forest_lane, well, street_south, plaza, rivals_enter · paths street_to_gate, gate_into_forest, along_fence, board_to_steve · cams A1_crane_street, A1_board_push, A1_kai_door, A1_kai_window, A1_forest_edge, A1_porch, A1_rivals, A1_into_forest
- steve_interior: photo_wall, poster_wall, steve_at_wall, sill_lamp, sill_compass, steve_at_window, door_in · cams A1_wall_push, A1_steve_cu, E_room_wide, E_sill_cu, cutaway_wide
- dark_forest: mark_tree_1, mark_decal_1, prints, bushes, pit, pit_sign, bridge_near, bridge_mid (z 0.48, on the log), bridge_far, far_bank_eyes, far_hut, shape_in_trees, trail_a, trail_b · paths trail, trail_after_bridge · cams A2_track_side, A2_mark_ms, A2_prints_low, A2_pov_trunks, A2_bushes, A2_pit_low, A2_bridge_wide (auto-nudged), A2_far_bank_pov, A2_knock_wide
- wick_hut: arrive, wick_door, stove_steve, stove_rocky, wick_table, music_box, mo_button, shadow_wall, window_fog, window_watch · path approach · cams A3_door_ms, A3_inside_wide, A3_cutaway, A3_shelf_pov, A3_shadow_wall, A3_ext_wide
- fog_forest: hero_stop, rivals, rivals_b, amber_light, eyes, net_drop, rocky_quit, ridge_view, ridge_tree, ridge_eyes · paths rivals_to_lure, to_ridge · cams A4_fog_wide, A4_rivals_lure, A4_eyes_wide, A4_net_ground, A4_ridge
- mine_entrance: approach, approach_b, entrance, inside_entrance, rocky_mouth, compass_rails, herobrine_outside, tunnel_far · paths run_in, steve_into_dark · cams A5_storm_wide, A5_from_inside, A5_tunnel_pov, A5_compass_low, A5_rocky_mouth
- mine_tunnels: start, torch_on_rails, scratch_main, junction, right_eyes, hide_beam, arrow_mark, flooded_mid, monocle, lanterns_start, slope_top, slope_bottom, track_end, sand, cavern_mouth · paths main, left_tunnel, left_after_dip, right_tunnel, cart_ride · cams B1_track_behind, B1_cart_back, B1_junction_wide, B1_right_pov, B1_left_chase, B1_flooded, B1_lanterns_wide, B1_slope_ride, B1_cavern_glow
- amber_cavern: mouth, rocky_hide, rocky_peek, seat_* (+facing toward the platform), seat_kai_stand, moth_*, platform (z 1.0), altar_front, herobrine_step, lantern_man, crack, wick_seat_steve · paths entrance_in, along_rows · cams B2_reveal_crane, B2_rows_track, B2_seat_steve, B2_rocky_cu, C_wide_behind, C_altar_cu
- forest_edge_end: all village marks + window_lamp, herobrine_stop, steve_at_gate · extra path kids_out_of_fog · cams E_forest_edge, E_kids_from_fog, E_porch, E_window_ext, E_endcard_hill

## Notes / limits
- Camera checks test the camera position only (not occlusion along the view); suggested cams were looked at only where a still was rendered (one per set). Check each shot's framing in your own QC.
- Vegetation: tall grass/flowers only within ~16–30 m of the action (no 1–3 px far plants); far forest = full voxel trees.
- Rain is a static streak mesh unless you call `rain_fall`; lightning = `add_lightning(I, frames=[...])`.
- Grade: stills use `v52/h35post2.py` (exposure per set: village 1.6, steve_interior 1.9, dark_forest 1.9, wick_hut 2.3, fog_forest 1.5, mine_entrance 1.4, mine_tunnels 1.8, amber_cavern 1.5, forest_edge_end 1.8); for kits use the compositor grade in `v52/hook/hook.py: setup_grade()`.
- Doors (door_lo/hi) and water are excluded from `solids`; `path` blocks are ground (z<0) and also excluded.
