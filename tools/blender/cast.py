"""The cast. Shared by make_atlases.py (Pillow) and make_humans.py (Blender + MPFB)."""
# tan = how much of the darker skin map is blended in; tint = (r,g,b) multiply on a desaturated outfit, None = original
CAST = [
 dict(id="m_karim", g=1, age=.5,  muscle=.6, weight=.45, height=.55, skin="young_caucasian_male2", tan=.30, cloth="male_casualsuit03", tint=None, shoes="shoes01", hair="short02", hcol=(.32,.27,.25), brow="eyebrow001", beard=.0),
 dict(id="m_tarek", g=1, age=.52, muscle=.65,weight=.5,  height=.54, skin="young_caucasian_male",  tan=.38, cloth="male_casualsuit05", tint=None, shoes="shoes02", hair="short01", hcol=(.8,.8,.8),  brow="eyebrow006", beard=.0),
 dict(id="m_hassan",g=1, age=.62, muscle=.6, weight=.62, height=.45, skin="middleage_caucasian_male", tan=.42, cloth="male_worksuit01", tint=None, shoes="shoes03", hair="short04", hcol=(.8,.8,.8), brow="eyebrow004", beard=.0),
 dict(id="m_basha", g=1, age=.66, muscle=.5, weight=.72, height=.55, skin="middleage_caucasian_male", tan=.25, cloth="male_elegantsuit01", tint=None, shoes="shoes03", hair="short04", hcol=(1.0,1.0,1.05), brow="eyebrow004", beard=.0),
 dict(id="m_haj",   g=1, age=.9,  muscle=.4, weight=.55, height=.42, skin="old_caucasian_male", tan=.32, cloth="male_casualsuit01", tint=(1.25,1.12,.92), shoes="shoes01", hair="short04", hcol=(3.6,3.6,3.5), brow="eyebrow004", beard=.0),
 dict(id="m_nubi",  g=1, age=.5,  muscle=.7, weight=.45, height=.56, skin="young_african_male", tan=0., cloth="male_casualsuit06", tint=None, shoes="shoes05", hair="afro01", hcol=(1,1,1), brow="eyebrow006", beard=.0),
 dict(id="m_sayed", g=1, age=.56, muscle=.5, weight=.8,  height=.45, skin="young_caucasian_male2", tan=.45, cloth="male_casualsuit03", tint=(.55,.95,.78), shoes="shoes04", hair="short01", hcol=(.8,.8,.8), brow="eyebrow004", beard=.0),
 dict(id="m_shady", g=1, age=.6,  muscle=.6, weight=.42, height=.55, skin="middleage_caucasian_male", tan=.36, cloth="male_elegantsuit01", tint=(.62,.56,.60), shoes="shoes03", hair="short04", hcol=(.7,.7,.7), brow="eyebrow006", hat="fedora01", beard=.0),
 dict(id="m_police",g=1, age=.55, muscle=.72,weight=.52, height=.54, skin="young_caucasian_male", tan=.34, cloth="male_casualsuit01", tint=(.34,.38,.50), shoes="shoes03", hair="short04", hcol=(.8,.8,.8), brow="eyebrow004", cap=True, beard=.0),
 dict(id="f_nour",  g=0, age=.5,  muscle=.45,weight=.45, height=.5,  skin="young_caucasian_female", tan=.26, cloth="female_casualsuit01", tint=(.52,.47,.5), shoes="shoes05", hair="long01", hcol=(.7,.62,.6), brow="eyebrow010", beard=.0),
 dict(id="f_mona",  g=0, age=.6,  muscle=.45,weight=.5,  height=.52, skin="middleage_caucasian_female", tan=.24, cloth="female_elegantsuit01", tint=None, shoes="shoes04", hair="bob01", hcol=(1,1,1), brow="eyebrow010", beard=.0),
 dict(id="f_heba",  g=0, age=.55, muscle=.45,weight=.6,  height=.45, skin="young_african_female", tan=0., cloth="female_elegantsuit01", tint=(.55,.85,1.25), shoes="shoes03", hair="braid01", hcol=(1,1,1), brow="eyebrow010", beard=.0),
 dict(id="f_tant",  g=0, age=.88, muscle=.4, weight=.7,  height=.38, skin="old_caucasian_female", tan=.28, cloth="female_elegantsuit01", tint=(.95,.72,1.05), shoes="shoes04", hair="bob02", hcol=(.8,.8,.8), brow="eyebrow010", beard=.0),
 dict(id="f_dina",  g=0, age=.48, muscle=.5, weight=.4,  height=.58, skin="young_caucasian_female2", tan=.34, cloth="female_casualsuit01", tint=(1.1,1.12,1.02), shoes="shoes06", hair="ponytail01", hcol=(.55,.5,.5), brow="eyebrow010", beard=.0),
]
# atlas slots: x, y (from top), w, h in a 2048 sheet
SLOTS = dict(skin=(0,0,1024,1024), cloth=(1024,0,1024,1024), shoes=(0,1024,512,512), eyes=(0,1536,256,256),
             brow=(256,1536,256,256), hat=(512,1536,512,512), solid=(512,1024,256,256), hair=(1024,1024,1024,1024))
SIZE = 2048
