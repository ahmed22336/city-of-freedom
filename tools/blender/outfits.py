"""Outfits made from MakeHuman community clothes: id -> (pieces, shoes). One piece fills the cloth slot, two pieces take a half each."""
M = dict(
 polo=(["namuhekam_male_polo_shirt", "elvs_jeans_straight_leg"], "punkduck_running_shoes_01"),
 tee=(["toigo_basic_tucked_t-shirt", "mindfront_male_trousers_1"], "culturalibre_sneakers"),
 hoodie=(["elvs_hooded_sweat_jacket1", "punkduck_male_classic_jeans"], "culturalibre_sneakers"),
 knit=(["mindfront_knitted_sweater_01", "mindfront_male_trousers_2"], "toigo_ankle_boots_male"),
 shirt=(["elvs_male_shirt_tie_tucked1", "elvs_male_trouser"], "mindfront_shoes_oxford_male"),
 open=(["elvs_male_shirt_untucked_bd1", "cortu_cargo_pants"], "toigo_ankle_boots_male"),
 boho=(["elvs_male_boho_top1", "toigo_wool_pants"], "dressupdoc_domsjeans1"),
 gym=(["elvs_male_athletic_tank1", "cortu_cargo_pants"], "punkduck_tennis_shoes"),
 suit=(["toigo_male_suit_3"], "mindfront_shoes_oxford_male"),
 dinner=(["toigo_suit_with_dinner_jacket"], "mindfront_shoes_oxford_male"),
 double=(["toigo_male_double-breasted_suit"], "mindfront_shoes_monk_strap_male"))
F = dict(
 hoodie=(["elvs_hooded_sweat_jacket1", "punkduck_female_tight_jeans"], "culturalibre_sneakers"),
 tee=(["joepal_crude_t-shirt_female", "mindfront_female_trousers_1"], "punkduck_running_shoes_01"),
 knit=(["mindfront_knitted_sweater_02", "elvs_jeans_bootcut"], "toigo_ankle_boots_female"),
 cardigan=(["mindfront_lusekofta", "elvs_disco_pants_skinny"], "punkduck_comfortable_sneakers"),
 blouse=(["elvs_ruffle_sleeve_peasant_blouse_1", "elvs_disco_pants_skinny"], "elvs_flatshoe_plain1"),
 polka=(["punkduck_lace_up_blouse", "punkduck_retro_polka_dot_skirt"], "toigo_ballet_flats"),
 coat=(["punkduck_winter_coat", "punkduck_female_tight_jeans"], "grinsegold_female_pirate_boots"),
 dress=(["mindfront_f_dress_02"], "toigo_ballet_flats"), tweed=(["mindfront_f_dress_11"], "toigo_stiletto_booties"),
 gown=(["punkduck_evening_gown"], "toigo_ballet_flats"), suit=(["toigo_female_suit_2"], "toigo_ballet_flats"))
def rects(n):   # x, y, w, h in the 2048 sheet
    return [(1024, 0, 1024, 1024)] if n == 1 else [(1024, 0, 512, 1024), (1536, 0, 512, 1024)]
WEARERS = ["m_karim", "m_tarek", "m_basha", "m_nubi", "m_sayed", "m_shady", "f_nour", "f_mona", "f_dina", "f_heba"]
