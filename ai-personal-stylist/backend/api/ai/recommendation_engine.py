"""
Outfit Recommendation Engine
=============================
Generates personalized outfit recommendations based on:
  - Skin tone (undertone + depth)
  - Occasion (Casual, Formal, Wedding, Party, Business, Date Night)
  - Weather (Hot, Cold, Rainy, Moderate)
  - Gender
  - Face shape (for styling tips)

Algorithm:
  1. Map undertone → primary color palette
  2. Filter by occasion and weather constraints
  3. Generate top/bottom/accessory combinations
  4. Compute confidence score using tone–color alignment matrix
  5. Add Indian outfit suggestions
  6. Add seasonal and face-shape styling tips
"""

import random
import logging

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────
#  MAKEUP DATABASE
# ─────────────────────────────────────────────

MAKEUP_DB = {
    'warm': {
        'light': {
            'foundation': {
                'shade_tip': 'Look for foundations with golden or peach undertones. Avoid pink or ashy shades.',
                'finishes': ['Satin', 'Dewy', 'Natural glow'],
                'shade_examples': ['Ivory with golden undertone', 'Warm beige', 'Nude peach'],
            },
            'blush': {
                'colors': [
                    {'name': 'Peach Bliss',    'hex': '#FFAC8E', 'desc': 'Brightens warm light skin beautifully'},
                    {'name': 'Warm Coral',      'hex': '#FF7F5E', 'desc': 'Adds a sun-kissed glow'},
                    {'name': 'Apricot Glow',   'hex': '#FBCEB1', 'desc': 'Delicate and feminine'},
                    {'name': 'Rose Gold',       'hex': '#B76E79', 'desc': 'Elegant and romantic'},
                ],
                'tip': 'Apply to the apples of cheeks and blend upward toward temples.',
            },
            'lip': {
                'colors': [
                    {'name': 'Coral Pink',      'hex': '#FF6B6B', 'desc': 'Perfect everyday pop of colour'},
                    {'name': 'Peachy Nude',     'hex': '#E8A87C', 'desc': 'Natural and effortless'},
                    {'name': 'Terracotta',      'hex': '#C36A2D', 'desc': 'Trendy warm-toned lip'},
                    {'name': 'Warm Berry',      'hex': '#8B2252', 'desc': 'Bold evening look'},
                    {'name': 'Golden Nude',     'hex': '#C8956C', 'desc': 'Classic and flattering'},
                ],
                'avoid': ['Cool-toned pinks', 'Blue-red shades', 'Stark white nudes'],
                'tip': 'Warm nudes, corals and terracottas are your signature shades.',
            },
            'eyeshadow': {
                'palettes': [
                    {'name': 'Golden Hour',     'shades': ['Champagne', 'Warm Bronze', 'Copper', 'Deep Brown'], 'hex': '#C9A060'},
                    {'name': 'Earthy Nude',     'shades': ['Vanilla', 'Caramel', 'Warm Taupe', 'Chocolate'], 'hex': '#A0714F'},
                    {'name': 'Peachy Dream',    'shades': ['Peach', 'Coral', 'Rose Gold', 'Burgundy'], 'hex': '#FFAC8E'},
                ],
                'tip': 'Warm golds, bronzes and earth tones make your eyes pop.',
                'liner': 'Brown or warm bronze eyeliner softens the look beautifully.',
            },
            'highlight': {
                'shades': ['Gold champagne', 'Rose gold', 'Warm pearl'],
                'tip': 'Apply to brow bone, inner corner and cupid\'s bow for a radiant glow.',
                'hex': '#F5DEB3',
            },
            'contour': {
                'shade': 'Warm taupe or soft brown — never grey or cool-toned',
                'tip': 'Use a matte bronzer one-two shades deeper than your skin as contour.',
                'hex': '#A0785A',
            },
            'nail': {
                'colors': [
                    {'name': 'Peachy Nude',  'hex': '#FFCBA4'},
                    {'name': 'Coral Red',    'hex': '#FF4F40'},
                    {'name': 'Warm Taupe',   'hex': '#B5967A'},
                    {'name': 'Gold',         'hex': '#FFD700'},
                    {'name': 'Burnt Orange', 'hex': '#CC5500'},
                ],
                'tip': 'Warm nudes, corals and earthy tones complement your skin beautifully.',
            },
        },
        'medium': {
            'foundation': {
                'shade_tip': 'Choose foundations with warm golden or honey undertones. NC shades (MAC) or warm beige tones work best.',
                'finishes': ['Satin', 'Natural', 'Semi-matte'],
                'shade_examples': ['Warm beige', 'Golden tan', 'Honey', 'Caramel'],
            },
            'blush': {
                'colors': [
                    {'name': 'Warm Terracotta', 'hex': '#C36A2D', 'desc': 'Stunning against medium warm skin'},
                    {'name': 'Bronzed Peach',   'hex': '#E0936A', 'desc': 'Natural sun-kissed look'},
                    {'name': 'Deep Coral',      'hex': '#FF5733', 'desc': 'Bold and vibrant'},
                    {'name': 'Warm Mauve',      'hex': '#B56576', 'desc': 'Sophisticated and warm'},
                ],
                'tip': 'Terracotta and bronzed shades are gorgeous on medium warm skin.',
            },
            'lip': {
                'colors': [
                    {'name': 'Terracotta Red',  'hex': '#B7410E', 'desc': 'A show-stopping signature look'},
                    {'name': 'Warm Brick',      'hex': '#9C4221', 'desc': 'Deep and glamorous'},
                    {'name': 'Tawny Nude',      'hex': '#C47B5A', 'desc': 'Your perfect everyday nude'},
                    {'name': 'Deep Coral',      'hex': '#E45826', 'desc': 'Vibrant and confident'},
                    {'name': 'Chocolate Berry', 'hex': '#6D3B3B', 'desc': 'Rich and dramatic'},
                ],
                'avoid': ['Pale pink nudes (too ashy)', 'Cool blue-toned reds', 'Frosty white gloss'],
                'tip': 'Terracotta, brick and warm-toned reds are absolutely stunning on you.',
            },
            'eyeshadow': {
                'palettes': [
                    {'name': 'Warm Spice',   'shades': ['Warm Sand', 'Copper', 'Burnt Sienna', 'Deep Mahogany'], 'hex': '#A0522D'},
                    {'name': 'Golden Earth', 'shades': ['Gold', 'Bronze', 'Deep Brown', 'Black Brown'], 'hex': '#CD853F'},
                    {'name': 'Sunset Glow',  'shades': ['Peach', 'Coral', 'Terracotta', 'Deep Plum'], 'hex': '#E2725B'},
                ],
                'tip': 'Copper, bronze and warm earth tones enhance your eye colour dramatically.',
                'liner': 'Dark brown or deep navy liner adds depth without being too harsh.',
            },
            'highlight': {
                'shades': ['Gold', 'Warm bronze', 'Copper shimmer'],
                'tip': 'Gold and copper highlighters create a stunning goddess glow on medium warm skin.',
                'hex': '#DAA520',
            },
            'contour': {
                'shade': 'Warm deep brown — a shade 2-3 tones deeper than your skin',
                'tip': 'Sculpt your features with a warm brown matte powder for a natural look.',
                'hex': '#7B4B2A',
            },
            'nail': {
                'colors': [
                    {'name': 'Terracotta',   'hex': '#E2725B'},
                    {'name': 'Warm Brown',   'hex': '#8B4513'},
                    {'name': 'Deep Coral',   'hex': '#FF5733'},
                    {'name': 'Olive Green',  'hex': '#808000'},
                    {'name': 'Burnt Orange', 'hex': '#CC5500'},
                ],
                'tip': 'Rich earth tones and warm reds make a bold statement with your skin tone.',
            },
        },
        'deep': {
            'foundation': {
                'shade_tip': 'Look for rich golden-brown or espresso foundations. Avoid ashy or pink-toned deep shades.',
                'finishes': ['Luminous', 'Dewy', 'Satin'],
                'shade_examples': ['Rich golden brown', 'Espresso', 'Deep caramel', 'Warm mahogany'],
            },
            'blush': {
                'colors': [
                    {'name': 'Deep Coral',    'hex': '#FF4500', 'desc': 'Pops beautifully on deep warm skin'},
                    {'name': 'Rich Terracotta','hex': '#9C3D0A', 'desc': 'Adds warmth and dimension'},
                    {'name': 'Deep Berry',    'hex': '#6D2B3D', 'desc': 'Dramatic and gorgeous'},
                    {'name': 'Bronze Glow',   'hex': '#8B5E3C', 'desc': 'Sun-kissed perfection'},
                ],
                'tip': 'Deep berry and rich terracotta shades are breathtaking on deep warm skin.',
            },
            'lip': {
                'colors': [
                    {'name': 'Deep Burgundy',  'hex': '#722F37', 'desc': 'Rich and regal'},
                    {'name': 'Warm Chocolate', 'hex': '#4A2C2A', 'desc': 'Deeply flattering nude'},
                    {'name': 'Brick Red',      'hex': '#8B2500', 'desc': 'Bold statement lip'},
                    {'name': 'Warm Plum',      'hex': '#6D3B47', 'desc': 'Sophisticated evening look'},
                    {'name': 'Saffron Orange', 'hex': '#FF6600', 'desc': 'Vibrant and unique'},
                ],
                'avoid': ['Light pink nudes (will look ashy)', 'Pale lavender', 'Pastel peach'],
                'tip': 'Rich warm shades like brick red, deep burgundy and chocolate brown are made for you.',
            },
            'eyeshadow': {
                'palettes': [
                    {'name': 'Bold Jewel',  'shades': ['Warm Gold', 'Copper', 'Deep Brown', 'Jet Black'], 'hex': '#8B6914'},
                    {'name': 'Rich Earth',  'shades': ['Burnt Orange', 'Sienna', 'Deep Mahogany', 'Black'], 'hex': '#6F4E37'},
                    {'name': 'Deep Glam',   'shades': ['Bronze', 'Deep Purple', 'Chocolate', 'Black'], 'hex': '#4A2C2A'},
                ],
                'tip': 'Bold golds, deep bronzes and jewel tones create a stunning look.',
                'liner': 'Black or deep plum liner makes a powerful statement. Consider graphic liner looks.',
            },
            'highlight': {
                'shades': ['Deep gold', 'Bronze', 'Warm copper — pigmented formulas work best'],
                'tip': 'Highly pigmented gold and bronze highlighters create an unmatched glow on deep skin.',
                'hex': '#B8860B',
            },
            'contour': {
                'shade': 'Deep cool brown — avoid grey which can look ashy',
                'tip': 'Contour with a deep brown 2-3 shades cooler and deeper than your skin for definition.',
                'hex': '#4A2C2A',
            },
            'nail': {
                'colors': [
                    {'name': 'Deep Burgundy', 'hex': '#722F37'},
                    {'name': 'Rich Gold',     'hex': '#FFD700'},
                    {'name': 'Dark Olive',    'hex': '#556B2F'},
                    {'name': 'Deep Plum',     'hex': '#580049'},
                    {'name': 'Brick Red',     'hex': '#8B2500'},
                ],
                'tip': 'Deep jewel tones, rich reds and metallic golds are stunning against deep skin.',
            },
        },
    },

    'cool': {
        'light': {
            'foundation': {
                'shade_tip': 'Choose foundations with pink, rose or neutral undertones. Avoid yellow or golden shades.',
                'finishes': ['Satin', 'Luminous', 'Dewy'],
                'shade_examples': ['Porcelain with pink undertone', 'Rose beige', 'Cool ivory'],
            },
            'blush': {
                'colors': [
                    {'name': 'Baby Pink',      'hex': '#FFB6C1', 'desc': 'Fresh and youthful'},
                    {'name': 'Soft Rose',      'hex': '#E8A0B4', 'desc': 'Romantic and elegant'},
                    {'name': 'Cool Mauve',     'hex': '#C8729A', 'desc': 'Sophisticated cool tone'},
                    {'name': 'Lavender Blush', 'hex': '#DCAFE0', 'desc': 'Unique and dreamy'},
                ],
                'tip': 'Pink and rose-toned blushes are your best friends.',
            },
            'lip': {
                'colors': [
                    {'name': 'Soft Pink',    'hex': '#FFB6C1', 'desc': 'Sweet everyday colour'},
                    {'name': 'Rose Red',     'hex': '#C21E56', 'desc': 'Classic and timeless'},
                    {'name': 'Cool Berry',   'hex': '#8B2252', 'desc': 'Bold and beautiful'},
                    {'name': 'Pink Nude',    'hex': '#E8A0B4', 'desc': 'Your perfect nude'},
                    {'name': 'Raspberry',    'hex': '#C0392B', 'desc': 'Vibrant statement look'},
                ],
                'avoid': ['Orange-toned reds', 'Brown nudes (too warm)', 'Terracotta shades'],
                'tip': 'Pink-toned nudes, cool reds and berry shades are made for you.',
            },
            'eyeshadow': {
                'palettes': [
                    {'name': 'Rosy Dream',  'shades': ['Pearl', 'Soft Pink', 'Rose Gold', 'Deep Plum'], 'hex': '#E8A0B4'},
                    {'name': 'Cool Smoke',  'shades': ['Silver', 'Lavender', 'Cool Grey', 'Black'], 'hex': '#9370DB'},
                    {'name': 'Ice Queen',   'shades': ['Icy Pink', 'Lilac', 'Cool Mauve', 'Deep Plum'], 'hex': '#B57EDC'},
                ],
                'tip': 'Purples, lavenders, cool pinks and silvers make your eyes mesmerising.',
                'liner': 'Dark plum, navy or classic black liner — all stunning choices.',
            },
            'highlight': {
                'shades': ['Silver pearl', 'Pink diamond', 'Icy lavender'],
                'tip': 'Cool-toned silver and pink highlights create an ethereal, luminous glow.',
                'hex': '#E8E8E8',
            },
            'contour': {
                'shade': 'Cool taupe or light grey-brown — avoid warm bronzy shades',
                'tip': 'A cool-toned taupe creates natural-looking shadows without warming your skin.',
                'hex': '#8B8680',
            },
            'nail': {
                'colors': [
                    {'name': 'Soft Pink',    'hex': '#FFB6C1'},
                    {'name': 'Lavender',     'hex': '#E6E6FA'},
                    {'name': 'Dusty Rose',   'hex': '#DCAE96'},
                    {'name': 'Berry',        'hex': '#8B2252'},
                    {'name': 'Icy Blue',     'hex': '#ADD8E6'},
                ],
                'tip': 'Cool pinks, lavenders and berry shades are perfectly in tune with your undertone.',
            },
        },
        'medium': {
            'foundation': {
                'shade_tip': 'Seek foundations with neutral-to-pink undertones. Avoid orange or yellow-heavy formulas.',
                'finishes': ['Satin', 'Natural', 'Semi-matte'],
                'shade_examples': ['Cool beige', 'Rose tan', 'Neutral medium', 'Sand with pink undertone'],
            },
            'blush': {
                'colors': [
                    {'name': 'Deep Rose',   'hex': '#C0657A', 'desc': 'Rich and romantic'},
                    {'name': 'Cool Mauve',  'hex': '#9D5A6C', 'desc': 'Elegant sophistication'},
                    {'name': 'Berry Flush', 'hex': '#8B3560', 'desc': 'Bold and beautiful'},
                    {'name': 'Pink Coral',  'hex': '#DB7093', 'desc': 'Bright and fresh'},
                ],
                'tip': 'Deep rose and cool mauve create stunning dimension on medium cool skin.',
            },
            'lip': {
                'colors': [
                    {'name': 'Cool Red',      'hex': '#C41E3A', 'desc': 'Classic power lip'},
                    {'name': 'Deep Berry',    'hex': '#8B2252', 'desc': 'Bold and dramatic'},
                    {'name': 'Rose Mauve',    'hex': '#B5729A', 'desc': 'Sophisticated nude'},
                    {'name': 'Plum',          'hex': '#8E4585', 'desc': 'Rich jewel-toned look'},
                    {'name': 'Raspberry Red', 'hex': '#C0392B', 'desc': 'Vibrant and confident'},
                ],
                'avoid': ['Brown nudes (too ashy)', 'Warm orange-reds', 'Terracotta'],
                'tip': 'Cool reds, deep berries and mauve nudes are your most flattering shades.',
            },
            'eyeshadow': {
                'palettes': [
                    {'name': 'Cool Jewel',  'shades': ['Bronze shimmer', 'Plum', 'Deep Purple', 'Black'], 'hex': '#8E4585'},
                    {'name': 'Navy Smoke',  'shades': ['Beige', 'Steel Blue', 'Navy', 'Black'], 'hex': '#4682B4'},
                    {'name': 'Berry Glam',  'shades': ['Mauve', 'Berry', 'Deep Wine', 'Espresso'], 'hex': '#8B2252'},
                ],
                'tip': 'Jewel tones — plum, sapphire, emerald — make your eyes absolutely stunning.',
                'liner': 'Deep navy, plum or black liner for dramatic, gorgeous definition.',
            },
            'highlight': {
                'shades': ['Silver champagne', 'Rose pearl', 'Icy pink'],
                'tip': 'Silver and rose-toned highlighters give you an otherworldly beautiful glow.',
                'hex': '#C0C0C0',
            },
            'contour': {
                'shade': 'Cool grey-brown or neutral taupe — avoid warm bronzers',
                'tip': 'A cool neutral matte shade sculpts beautifully without adding warmth to your skin.',
                'hex': '#7D6E6E',
            },
            'nail': {
                'colors': [
                    {'name': 'Deep Berry',  'hex': '#8B2252'},
                    {'name': 'Plum',        'hex': '#8E4585'},
                    {'name': 'Cool Red',    'hex': '#C41E3A'},
                    {'name': 'Mauve',       'hex': '#B5729A'},
                    {'name': 'Navy Blue',   'hex': '#000080'},
                ],
                'tip': 'Deep berries, plums and cool reds create a polished, sophisticated look.',
            },
        },
        'deep': {
            'foundation': {
                'shade_tip': 'Look for rich cool-brown or ebony foundations with neutral or pink undertones.',
                'finishes': ['Luminous', 'Satin', 'Natural'],
                'shade_examples': ['Deep cool brown', 'Espresso with neutral undertone', 'Rich ebony'],
            },
            'blush': {
                'colors': [
                    {'name': 'Deep Plum',    'hex': '#580049', 'desc': 'Regal and stunning'},
                    {'name': 'Rich Berry',   'hex': '#6D2B3D', 'desc': 'Deep and gorgeous'},
                    {'name': 'Cool Wine',    'hex': '#722F37', 'desc': 'Dramatic and beautiful'},
                    {'name': 'Deep Fuchsia', 'hex': '#C2185B', 'desc': 'Bold and vibrant'},
                ],
                'tip': 'Deep berry and plum pigmented blushes show up beautifully on deep skin.',
            },
            'lip': {
                'colors': [
                    {'name': 'Deep Plum',     'hex': '#580049', 'desc': 'Stunning and regal'},
                    {'name': 'Bright Fuchsia','hex': '#C2185B', 'desc': 'Bold and vibrant'},
                    {'name': 'Deep Burgundy', 'hex': '#722F37', 'desc': 'Rich and glamorous'},
                    {'name': 'Cool Berry',    'hex': '#8B2252', 'desc': 'Beautiful contrast'},
                    {'name': 'True Red',      'hex': '#CC0000', 'desc': 'Classic perfection'},
                ],
                'avoid': ['Light pastel nudes (invisible)', 'Very pale pink', 'Frosty white gloss'],
                'tip': 'Rich plums, deep berries and true reds create a breathtaking contrast.',
            },
            'eyeshadow': {
                'palettes': [
                    {'name': 'Jewel Glam',   'shades': ['Violet', 'Deep Purple', 'Sapphire', 'Black'], 'hex': '#4B0082'},
                    {'name': 'Midnight',     'shades': ['Silver', 'Cobalt', 'Navy', 'Black'], 'hex': '#191970'},
                    {'name': 'Rich Plum',    'shades': ['Taupe', 'Berry', 'Deep Wine', 'Black'], 'hex': '#722F37'},
                ],
                'tip': 'Jewel tones, deep metallics and rich pigments create show-stopping eye looks.',
                'liner': 'Bold black, deep purple or cobalt blue — go dramatic, it suits you perfectly.',
            },
            'highlight': {
                'shades': ['Deep gold', 'Fuchsia shimmer', 'Rich bronze — highly pigmented formulas essential'],
                'tip': 'Highly pigmented gold and bronze highlighters create a magnificent glow on deep skin.',
                'hex': '#B8860B',
            },
            'contour': {
                'shade': 'Deep cool brown or espresso — well-pigmented products work best',
                'tip': 'Use a highly pigmented matte deep brown for definition that actually shows.',
                'hex': '#3D1C02',
            },
            'nail': {
                'colors': [
                    {'name': 'Bright Fuchsia','hex': '#C2185B'},
                    {'name': 'Deep Plum',     'hex': '#580049'},
                    {'name': 'Cobalt Blue',   'hex': '#0047AB'},
                    {'name': 'True Red',      'hex': '#CC0000'},
                    {'name': 'Emerald',       'hex': '#50C878'},
                ],
                'tip': 'Bold, saturated colours — fuchsia, cobalt, emerald — make a powerful statement.',
            },
        },
    },

    'neutral': {
        'light': {
            'foundation': {
                'shade_tip': 'Neutral foundations work perfectly — you can wear both warm and cool-toned shades.',
                'finishes': ['Any finish works — satin and natural are universally flattering'],
                'shade_examples': ['Light neutral beige', 'Soft ivory with balanced undertone'],
            },
            'blush': {
                'colors': [
                    {'name': 'Soft Pink',   'hex': '#FFB6C1', 'desc': 'Classic and beautiful'},
                    {'name': 'Peach Rose',  'hex': '#E8A0A0', 'desc': 'Balanced and flattering'},
                    {'name': 'Dusty Rose',  'hex': '#C9A0A0', 'desc': 'Sophisticated muted tone'},
                    {'name': 'Warm Mauve',  'hex': '#B56576', 'desc': 'Versatile and elegant'},
                ],
                'tip': 'You have the flexibility to wear both warm and cool blush tones.',
            },
            'lip': {
                'colors': [
                    {'name': 'Rose Nude',    'hex': '#E8A0B4', 'desc': 'Your go-to everyday shade'},
                    {'name': 'Mauve',        'hex': '#B5729A', 'desc': 'Universally flattering'},
                    {'name': 'Classic Red',  'hex': '#CC0000', 'desc': 'Timeless power look'},
                    {'name': 'Dusty Pink',   'hex': '#C9A0A0', 'desc': 'Effortlessly chic'},
                    {'name': 'Caramel Nude', 'hex': '#C8956C', 'desc': 'Warm nude option'},
                ],
                'avoid': ['Extremely cool blue-reds or very orange-reds — choose balanced tones'],
                'tip': 'Mauves, dusty roses and balanced nudes are your signature shades.',
            },
            'eyeshadow': {
                'palettes': [
                    {'name': 'Balanced Beauty', 'shades': ['Champagne', 'Taupe', 'Mauve', 'Deep Brown'], 'hex': '#C9A0A0'},
                    {'name': 'Everyday Glam',   'shades': ['Beige', 'Warm Grey', 'Plum', 'Black'], 'hex': '#B5A0A0'},
                    {'name': 'Neutral Smoke',   'shades': ['Ivory', 'Dusty Rose', 'Mauve', 'Espresso'], 'hex': '#A0807A'},
                ],
                'tip': 'Taupe, mauve and dusty rose shadows work beautifully with your balanced skin.',
                'liner': 'Brown or soft black liner — both work perfectly for your skin tone.',
            },
            'highlight': {
                'shades': ['Soft champagne', 'Rose pearl', 'Warm silver'],
                'tip': 'Both warm and cool highlights work — choose based on your mood and the occasion.',
                'hex': '#F0E6D0',
            },
            'contour': {
                'shade': 'Neutral taupe — neither too warm nor too cool',
                'tip': 'A neutral taupe contour shade works in perfect harmony with your balanced undertone.',
                'hex': '#9A8070',
            },
            'nail': {
                'colors': [
                    {'name': 'Dusty Rose',  'hex': '#C9A0A0'},
                    {'name': 'Mauve',       'hex': '#B5729A'},
                    {'name': 'Warm Taupe',  'hex': '#B5967A'},
                    {'name': 'Classic Red', 'hex': '#CC0000'},
                    {'name': 'Nude Beige',  'hex': '#E8D5B7'},
                ],
                'tip': 'Your neutral undertone means both warm and cool nail shades look great on you.',
            },
        },
        'medium': {
            'foundation': {
                'shade_tip': 'Neutral medium foundations are your sweet spot — look for balanced beige tones.',
                'finishes': ['Satin', 'Natural', 'Any finish'],
                'shade_examples': ['Medium neutral beige', 'Warm sand', 'Balanced tan'],
            },
            'blush': {
                'colors': [
                    {'name': 'Warm Rose',    'hex': '#C08080', 'desc': 'Balanced and beautiful'},
                    {'name': 'Dusty Mauve',  'hex': '#A07080', 'desc': 'Sophisticated tone'},
                    {'name': 'Peach Mauve',  'hex': '#D09080', 'desc': 'Fresh and natural'},
                    {'name': 'Soft Berry',   'hex': '#906070', 'desc': 'Elegant flush of colour'},
                ],
                'tip': 'Dusty mauves and warm roses bring life to your medium neutral complexion.',
            },
            'lip': {
                'colors': [
                    {'name': 'Mauve Nude',    'hex': '#B5729A', 'desc': 'Your perfect nude'},
                    {'name': 'Warm Berry',    'hex': '#8B3A52', 'desc': 'Rich and flattering'},
                    {'name': 'Balanced Red',  'hex': '#CC2200', 'desc': 'Classic red that works'},
                    {'name': 'Dusty Rose',    'hex': '#C9A0A0', 'desc': 'Chic everyday choice'},
                    {'name': 'Deep Plum',     'hex': '#7B3F6E', 'desc': 'Bold evening drama'},
                ],
                'avoid': ['Extreme shades — very warm or very cool; balanced tones are always best'],
                'tip': 'Mauves, dusty roses and balanced tones are your most flattering shades.',
            },
            'eyeshadow': {
                'palettes': [
                    {'name': 'Warm Neutral',  'shades': ['Taupe', 'Warm Brown', 'Mauve', 'Espresso'], 'hex': '#A08060'},
                    {'name': 'Soft Glam',     'shades': ['Champagne', 'Dusty Rose', 'Berry', 'Black Brown'], 'hex': '#C09090'},
                    {'name': 'Everyday Chic', 'shades': ['Beige', 'Warm Grey', 'Deep Taupe', 'Black'], 'hex': '#907070'},
                ],
                'tip': 'Warm neutrals and soft berry tones are effortlessly flattering for your skin.',
                'liner': 'Deep brown or black — both look equally beautiful.',
            },
            'highlight': {
                'shades': ['Warm champagne', 'Soft gold', 'Rose shimmer'],
                'tip': 'Warm champagne and soft gold highlighters create a beautiful glow.',
                'hex': '#E8C87A',
            },
            'contour': {
                'shade': 'Warm taupe or neutral brown',
                'tip': 'A balanced neutral-warm matte shade contours without adding too much warmth.',
                'hex': '#8C7060',
            },
            'nail': {
                'colors': [
                    {'name': 'Warm Mauve',  'hex': '#B5729A'},
                    {'name': 'Sage Green',  'hex': '#8FBC8F'},
                    {'name': 'Dusty Rose',  'hex': '#C9A0A0'},
                    {'name': 'Deep Berry',  'hex': '#8B3A52'},
                    {'name': 'Warm Taupe',  'hex': '#B5967A'},
                ],
                'tip': 'Warm mauves, sages and dusty roses look effortlessly chic on your balanced skin.',
            },
        },
        'deep': {
            'foundation': {
                'shade_tip': 'Look for rich neutral deep foundations — neither golden nor ashy, perfectly balanced.',
                'finishes': ['Luminous', 'Satin', 'Natural glow'],
                'shade_examples': ['Deep neutral brown', 'Rich balanced espresso', 'Deep warm neutral'],
            },
            'blush': {
                'colors': [
                    {'name': 'Deep Berry',   'hex': '#6D2B3D', 'desc': 'Rich and stunning'},
                    {'name': 'Warm Wine',    'hex': '#722F37', 'desc': 'Deeply flattering'},
                    {'name': 'Rich Plum',    'hex': '#580049', 'desc': 'Regal and beautiful'},
                    {'name': 'Deep Rose',    'hex': '#803050', 'desc': 'Vibrant pop of colour'},
                ],
                'tip': 'Deep, pigmented shades are key — lighter blushes won\'t show on deep skin.',
            },
            'lip': {
                'colors': [
                    {'name': 'Warm Plum',    'hex': '#6D3B47', 'desc': 'Perfectly balanced deep shade'},
                    {'name': 'Rich Berry',   'hex': '#722F37', 'desc': 'Beautiful depth'},
                    {'name': 'True Red',     'hex': '#CC0000', 'desc': 'A stunning classic'},
                    {'name': 'Deep Mauve',   'hex': '#7B3F6E', 'desc': 'Sophisticated and striking'},
                    {'name': 'Bright Coral', 'hex': '#FF4500', 'desc': 'Bold vibrant contrast'},
                ],
                'avoid': ['Light pastel nudes (disappear on skin)', 'Frosty pale shades'],
                'tip': 'Rich plums, true reds and warm berries create a stunning contrast on deep skin.',
            },
            'eyeshadow': {
                'palettes': [
                    {'name': 'Rich Neutral',  'shades': ['Warm Gold', 'Bronze', 'Deep Brown', 'Black'], 'hex': '#6F4E37'},
                    {'name': 'Deep Drama',    'shades': ['Taupe', 'Berry', 'Deep Plum', 'Black'], 'hex': '#4A2C2A'},
                    {'name': 'Jewel Tones',   'shades': ['Emerald', 'Sapphire', 'Deep Purple', 'Black'], 'hex': '#355E3B'},
                ],
                'tip': 'Both warm and cool tones work — from rich golds to deep jewel tones.',
                'liner': 'Go bold — deep black, cobalt or plum liner makes a magnificent statement.',
            },
            'highlight': {
                'shades': ['Deep gold', 'Rich bronze', 'Warm copper — must be highly pigmented'],
                'tip': 'Richly pigmented gold and bronze highlighters are absolutely stunning on deep skin.',
                'hex': '#A07840',
            },
            'contour': {
                'shade': 'Deep balanced brown — well-pigmented and neutral',
                'tip': 'A deep neutral brown contour shade creates beautiful sculpting on deep skin.',
                'hex': '#4A3020',
            },
            'nail': {
                'colors': [
                    {'name': 'Rich Berry',    'hex': '#722F37'},
                    {'name': 'Emerald',       'hex': '#50C878'},
                    {'name': 'Deep Plum',     'hex': '#580049'},
                    {'name': 'Bright Red',    'hex': '#CC0000'},
                    {'name': 'Warm Brown',    'hex': '#8B4513'},
                ],
                'tip': 'Jewel tones and rich pigmented shades create beautiful contrast with deep skin.',
            },
        },
    },
}

# ─────────────────────────────────────────────
#  OCCASION MAKEUP LOOKS
# ─────────────────────────────────────────────

OCCASION_MAKEUP = {
    'casual': {
        'look_name': 'Fresh & Natural',
        'description': 'Light coverage foundation or tinted moisturiser, soft blush, mascara and a tinted lip balm or nude lip. The goal is your best skin, naturally enhanced.',
        'key_products': ['Tinted moisturiser or BB cream', 'Cream blush', 'Mascara', 'Tinted lip balm', 'Clear brow gel'],
        'time': '5–10 minutes',
        'intensity': 'Light',
    },
    'formal': {
        'look_name': 'Polished Professional',
        'description': 'Full-coverage foundation, defined brows, neutral eyeshadow, subtle eyeliner, blush, and a sophisticated lip in a nude or deep tone.',
        'key_products': ['Full coverage foundation', 'Setting powder', 'Neutral eyeshadow', 'Pencil eyeliner', 'Blush', 'Long-wear lipstick'],
        'time': '15–20 minutes',
        'intensity': 'Medium',
    },
    'wedding': {
        'look_name': 'Bridal Radiance',
        'description': 'Flawless long-wear base, soft glamorous eyes with lashes, contour and highlight, a beautiful blush, and a show-stopping lip. Built to last all day and photograph beautifully.',
        'key_products': ['Long-wear foundation + primer', 'Setting spray', 'False lashes', 'Contour + highlight', 'Statement blush', 'Long-wear lip colour + liner', 'Bridal glow setting powder'],
        'time': '45–60 minutes',
        'intensity': 'Full Glam',
    },
    'party': {
        'look_name': 'Glam Night Out',
        'description': 'Bold eyes or a statement lip (choose one as the focus), dewy glowing skin, a dramatic highlight and well-defined brows for a head-turning look.',
        'key_products': ['Dewy foundation', 'Highlighter', 'Dramatic eyeshadow or bold lip', 'Volumising mascara or lashes', 'Setting spray'],
        'time': '20–30 minutes',
        'intensity': 'High',
    },
    'business': {
        'look_name': 'Executive Elegance',
        'description': 'Polished, put-together and confident. Skin-like foundation, groomed brows, subtle eye definition, a soft blush and a professional lip — either a neutral nude or a refined dark shade.',
        'key_products': ['Medium coverage foundation', 'Brow pencil', 'Taupe eyeshadow', 'Brown eyeliner', 'Matte blush', 'Matte lip colour'],
        'time': '15–20 minutes',
        'intensity': 'Medium',
    },
    'date': {
        'look_name': 'Romantic Glow',
        'description': 'Soft, luminous skin, fluttery lashes, a warm romantic blush and a beautiful lip. The goal is effortlessly attractive and memorable.',
        'key_products': ['Glowy foundation', 'Blush + bronzer duo', 'Lengthening mascara', 'Romantic lip colour', 'Subtle highlight'],
        'time': '15–25 minutes',
        'intensity': 'Medium-High',
    },
}

# ─────────────────────────────────────────────
#  COLOR PALETTE DATABASE
# ─────────────────────────────────────────────

COLOR_PALETTES = {
    'warm': {
        'light': {
            'best': [
                {'name': 'Warm Ivory',       'hex': '#FFFFF0', 'score': 95},
                {'name': 'Peach Blush',       'hex': '#FFCBA4', 'score': 93},
                {'name': 'Coral',             'hex': '#FF6B6B', 'score': 91},
                {'name': 'Golden Yellow',     'hex': '#FFD700', 'score': 89},
                {'name': 'Terracotta',        'hex': '#E2725B', 'score': 87},
                {'name': 'Warm Beige',        'hex': '#C9B99A', 'score': 86},
                {'name': 'Burnt Orange',      'hex': '#CC5500', 'score': 84},
                {'name': 'Caramel Brown',     'hex': '#A0522D', 'score': 82},
            ],
            'avoid': [
                {'name': 'Stark White',  'hex': '#FFFFFF'},
                {'name': 'Icy Blue',     'hex': '#ADD8E6'},
                {'name': 'Neon Green',   'hex': '#39FF14'},
                {'name': 'Cool Lavender','hex': '#B57EDC'},
            ]
        },
        'medium': {
            'best': [
                {'name': 'Mustard Yellow',  'hex': '#FFDB58', 'score': 96},
                {'name': 'Olive Green',     'hex': '#808000', 'score': 94},
                {'name': 'Rich Burgundy',   'hex': '#800020', 'score': 92},
                {'name': 'Warm Rust',       'hex': '#B7410E', 'score': 90},
                {'name': 'Chocolate Brown', 'hex': '#7B3F00', 'score': 88},
                {'name': 'Forest Green',    'hex': '#228B22', 'score': 86},
                {'name': 'Golden Amber',    'hex': '#FFBF00', 'score': 85},
                {'name': 'Copper',          'hex': '#B87333', 'score': 83},
            ],
            'avoid': [
                {'name': 'Pastel Pink',  'hex': '#FFD1DC'},
                {'name': 'Baby Blue',    'hex': '#89CFF0'},
                {'name': 'Silver Grey',  'hex': '#C0C0C0'},
                {'name': 'Mint Green',   'hex': '#98FF98'},
            ]
        },
        'deep': {
            'best': [
                {'name': 'Deep Burgundy',   'hex': '#722F37', 'score': 97},
                {'name': 'Rich Chocolate',  'hex': '#4A2C2A', 'score': 95},
                {'name': 'Earth Brown',     'hex': '#6F4E37', 'score': 93},
                {'name': 'Warm Orange',     'hex': '#FF8C00', 'score': 91},
                {'name': 'Dark Olive',      'hex': '#556B2F', 'score': 89},
                {'name': 'Deep Teal',       'hex': '#008080', 'score': 87},
                {'name': 'Saffron',         'hex': '#FF9933', 'score': 86},
                {'name': 'Mahogany',        'hex': '#C04000', 'score': 84},
            ],
            'avoid': [
                {'name': 'Neon Yellow',  'hex': '#FFFF00'},
                {'name': 'Pastel Peach', 'hex': '#FFCBA4'},
                {'name': 'Ice Pink',     'hex': '#FFB6C1'},
                {'name': 'Light Grey',   'hex': '#D3D3D3'},
            ]
        }
    },

    'cool': {
        'light': {
            'best': [
                {'name': 'Soft Lavender',  'hex': '#E6E6FA', 'score': 95},
                {'name': 'Sky Blue',       'hex': '#87CEEB', 'score': 93},
                {'name': 'Rose Pink',      'hex': '#FF007F', 'score': 91},
                {'name': 'Cool Mint',      'hex': '#98FF98', 'score': 89},
                {'name': 'Pearl White',    'hex': '#F8F8FF', 'score': 88},
                {'name': 'Powder Blue',    'hex': '#B0E0E6', 'score': 86},
                {'name': 'Blush Pink',     'hex': '#FFB6C1', 'score': 84},
                {'name': 'Lilac',          'hex': '#C8A2C8', 'score': 83},
            ],
            'avoid': [
                {'name': 'Warm Orange',    'hex': '#FF8C00'},
                {'name': 'Mustard',        'hex': '#FFDB58'},
                {'name': 'Earth Brown',    'hex': '#8B4513'},
                {'name': 'Coral',          'hex': '#FF6B6B'},
            ]
        },
        'medium': {
            'best': [
                {'name': 'Royal Blue',     'hex': '#4169E1', 'score': 97},
                {'name': 'Amethyst Purple','hex': '#9966CC', 'score': 95},
                {'name': 'Emerald Green',  'hex': '#50C878', 'score': 93},
                {'name': 'Cobalt Blue',    'hex': '#0047AB', 'score': 91},
                {'name': 'Deep Plum',      'hex': '#8E4585', 'score': 89},
                {'name': 'Steel Blue',     'hex': '#4682B4', 'score': 87},
                {'name': 'Teal',           'hex': '#008080', 'score': 85},
                {'name': 'Cool Rose',      'hex': '#B76E79', 'score': 83},
            ],
            'avoid': [
                {'name': 'Terracotta',    'hex': '#E2725B'},
                {'name': 'Warm Brown',    'hex': '#A0522D'},
                {'name': 'Olive',         'hex': '#808000'},
                {'name': 'Gold',          'hex': '#FFD700'},
            ]
        },
        'deep': {
            'best': [
                {'name': 'Midnight Navy',  'hex': '#191970', 'score': 97},
                {'name': 'Deep Violet',    'hex': '#4B0082', 'score': 95},
                {'name': 'Dark Teal',      'hex': '#008080', 'score': 93},
                {'name': 'Sapphire',       'hex': '#0F52BA', 'score': 91},
                {'name': 'Deep Rose',      'hex': '#C71585', 'score': 89},
                {'name': 'Charcoal',       'hex': '#36454F', 'score': 87},
                {'name': 'Forest Green',   'hex': '#228B22', 'score': 85},
                {'name': 'Berry Purple',   'hex': '#800080', 'score': 84},
            ],
            'avoid': [
                {'name': 'Warm Beige',  'hex': '#C9B99A'},
                {'name': 'Caramel',     'hex': '#C19A6B'},
                {'name': 'Salmon',      'hex': '#FA8072'},
                {'name': 'Orange',      'hex': '#FFA500'},
            ]
        }
    },

    'neutral': {
        'light': {
            'best': [
                {'name': 'Soft White',      'hex': '#F5F5F5', 'score': 90},
                {'name': 'Light Mauve',     'hex': '#DDA0DD', 'score': 89},
                {'name': 'Sage Green',      'hex': '#8FBC8F', 'score': 88},
                {'name': 'Warm Taupe',      'hex': '#D2B48C', 'score': 87},
                {'name': 'Dusty Rose',      'hex': '#C9A0A0', 'score': 86},
                {'name': 'Soft Teal',       'hex': '#80CBC4', 'score': 85},
                {'name': 'Champagne',       'hex': '#F7E7CE', 'score': 84},
                {'name': 'Nude Beige',      'hex': '#E8D5B7', 'score': 83},
            ],
            'avoid': [
                {'name': 'Harsh Neon',    'hex': '#39FF14'},
                {'name': 'Pure Black',    'hex': '#000000'},
            ]
        },
        'medium': {
            'best': [
                {'name': 'Dusty Rose',      'hex': '#DCAE96', 'score': 92},
                {'name': 'Sage Green',      'hex': '#77815C', 'score': 91},
                {'name': 'Warm Taupe',      'hex': '#B5A397', 'score': 90},
                {'name': 'Muted Teal',      'hex': '#5F9EA0', 'score': 89},
                {'name': 'Soft Periwinkle', 'hex': '#7B82BE', 'score': 88},
                {'name': 'Warm Stone',      'hex': '#928E85', 'score': 87},
                {'name': 'Blush',           'hex': '#DE8A8A', 'score': 86},
                {'name': 'Slate Blue',      'hex': '#6A7FA6', 'score': 85},
            ],
            'avoid': [
                {'name': 'Harsh Yellow', 'hex': '#FFFF00'},
                {'name': 'Neon Colors',  'hex': '#FF00FF'},
            ]
        },
        'deep': {
            'best': [
                {'name': 'Rich Jewel Tones', 'hex': '#008080', 'score': 93},
                {'name': 'Deep Wine',        'hex': '#722F37', 'score': 92},
                {'name': 'Charcoal',         'hex': '#36454F', 'score': 91},
                {'name': 'Deep Chocolate',   'hex': '#3D1C02', 'score': 90},
                {'name': 'Deep Navy',        'hex': '#000080', 'score': 89},
                {'name': 'Forest Green',     'hex': '#228B22', 'score': 88},
                {'name': 'Warm Black',       'hex': '#1C1C1C', 'score': 87},
                {'name': 'Deep Plum',        'hex': '#580049', 'score': 86},
            ],
            'avoid': [
                {'name': 'Pastel Tones', 'hex': '#FFB6C1'},
                {'name': 'Neon Brights', 'hex': '#39FF14'},
            ]
        }
    }
}

# ─────────────────────────────────────────────
#  OUTFIT DATABASE
# ─────────────────────────────────────────────

OUTFITS_DB = {
    'warm': {
        'male': {
            'casual': {
                'top': ['Mustard linen shirt', 'Burnt orange polo', 'Olive green tee', 'Caramel sweatshirt', 'Warm rust Henley'],
                'bottom': ['Khaki chinos', 'Dark olive trousers', 'Brown denim jeans', 'Cream linen pants', 'Beige shorts'],
                'accessories': ['Brown leather belt', 'Gold-toned watch', 'Caramel loafers', 'Tan canvas sneakers', 'Cognac wallet'],
            },
            'formal': {
                'top': ['Warm beige dress shirt', 'Chocolate brown suit', 'Terracotta tie', 'Ivory Oxford shirt', 'Burnt sienna blazer'],
                'bottom': ['Dark chocolate trousers', 'Warm camel suit pants', 'Brown dress pants', 'Deep mahogany slacks'],
                'accessories': ['Brown leather Oxford shoes', 'Gold cufflinks', 'Caramel leather belt', 'Cognac briefcase'],
            },
            'wedding': {
                'top': ['Cream sherwani with gold embroidery', 'Ivory bandhgala suit', 'Gold-accented kurta', 'Warm ivory tuxedo'],
                'bottom': ['Cream dhoti pants', 'Gold churidar', 'Ivory dress trousers', 'Beige jodhpuri pants'],
                'accessories': ['Gold mojari shoes', 'Pearl brooch', 'Silk pocket square', 'Gold turban'],
            },
            'party': {
                'top': ['Burnt orange velvet blazer', 'Warm bronze shirt', 'Terracotta slim-fit shirt', 'Copper-tone turtleneck'],
                'bottom': ['Dark chocolate skinny jeans', 'Brown slim trousers', 'Deep olive chinos'],
                'accessories': ['Chelsea boots', 'Gold chain necklace', 'Bronze watch', 'Caramel leather jacket'],
            },
        },
        'female': {
            'casual': {
                'top': ['Mustard wrap blouse', 'Terracotta tie-dye tee', 'Warm coral tank', 'Burnt orange off-shoulder', 'Peach floral top'],
                'bottom': ['Khaki wide-leg pants', 'Brown A-line skirt', 'Olive cargo pants', 'Caramel midi skirt', 'Beige culottes'],
                'accessories': ['Gold hoop earrings', 'Tan leather sandals', 'Brown tote bag', 'Cognac belt', 'Warm beige hat'],
            },
            'formal': {
                'top': ['Ivory silk blouse', 'Warm beige blazer', 'Terracotta tailored jacket', 'Camel sheath dress'],
                'bottom': ['Chocolate pencil skirt', 'Warm taupe trousers', 'Caramel A-line skirt', 'Brown wide-leg pants'],
                'accessories': ['Gold stud earrings', 'Nude pumps', 'Brown leather handbag', 'Gold bangle'],
            },
            'wedding': {
                'top': ['Peach and gold lehenga choli', 'Warm ivory saree with gold border', 'Terracotta silk anarkali'],
                'bottom': ['Gold lehenga skirt', 'Cream silk saree drape', 'Saffron sharara'],
                'accessories': ['Gold kundan jewelry set', 'Embroidered potli bag', 'Gold juttis', 'Maang tikka'],
            },
            'party': {
                'top': ['Gold sequin top', 'Burnt orange satin blouse', 'Copper metallic dress', 'Warm bronze halter'],
                'bottom': ['Chocolate faux leather skirt', 'Burnt orange flared pants', 'Dark olive tailored shorts'],
                'accessories': ['Gold statement earrings', 'Bronze strappy heels', 'Copper clutch'],
            },
        }
    },

    'cool': {
        'male': {
            'casual': {
                'top': ['Cobalt blue polo', 'Steel blue linen shirt', 'Navy tee', 'Royal blue hoodie', 'Periwinkle Oxford shirt'],
                'bottom': ['Classic blue jeans', 'Navy chinos', 'Slate grey trousers', 'Dark denim jeans', 'Charcoal joggers'],
                'accessories': ['Silver watch', 'Blue suede sneakers', 'Grey leather belt', 'Navy canvas tote'],
            },
            'formal': {
                'top': ['Crisp white dress shirt', 'Midnight navy suit', 'Cool grey blazer', 'Steel blue tie', 'Lavender pocket square'],
                'bottom': ['Navy dress pants', 'Charcoal suit trousers', 'Slate grey slacks', 'Deep blue dress pants'],
                'accessories': ['Black Oxford shoes', 'Silver cufflinks', 'Grey silk tie', 'Charcoal leather belt'],
            },
            'wedding': {
                'top': ['Navy blue sherwani', 'Midnight kurta with silver embroidery', 'Steel blue bandhgala', 'Royal blue tuxedo'],
                'bottom': ['Charcoal churidar', 'Navy dress trousers', 'Silver-grey jodhpuri pants'],
                'accessories': ['Silver mojari', 'Diamond brooch', 'Blue silk safa', 'Pearl cufflinks'],
            },
            'party': {
                'top': ['Royal purple velvet blazer', 'Cobalt blue slim shirt', 'Navy metallic tee', 'Deep blue turtleneck'],
                'bottom': ['Charcoal slim jeans', 'Midnight blue trousers', 'Dark navy chinos'],
                'accessories': ['Black Chelsea boots', 'Silver chain', 'Sapphire-toned watch'],
            },
        },
        'female': {
            'casual': {
                'top': ['Lavender wrap top', 'Sky blue linen blouse', 'Dusty rose tee', 'Periwinkle off-shoulder', 'Cool mint tank'],
                'bottom': ['Navy wide-leg jeans', 'Slate grey midi skirt', 'Lavender linen pants', 'Blue denim shorts', 'Charcoal culottes'],
                'accessories': ['Silver hoop earrings', 'Blue espadrilles', 'Lavender crossbody bag', 'Silver bangle'],
            },
            'formal': {
                'top': ['Sapphire silk blouse', 'Cool grey blazer', 'Navy pencil dress', 'Cobalt tailored jacket'],
                'bottom': ['Charcoal pencil skirt', 'Navy A-line skirt', 'Slate trousers', 'Midnight wide-leg pants'],
                'accessories': ['Pearl earrings', 'Navy pumps', 'Silver handbag', 'Sapphire pendant'],
            },
            'wedding': {
                'top': ['Sapphire blue saree with silver zari', 'Lavender lehenga choli', 'Navy silk anarkali with silver work'],
                'bottom': ['Silver sharara', 'Blue lehenga skirt', 'Indigo drape saree'],
                'accessories': ['Silver kundan jewelry', 'Blue embroidered clutch', 'Silver juttis', 'Diamond maang tikka'],
            },
            'party': {
                'top': ['Cobalt sequin dress', 'Sapphire satin blouse', 'Lavender metallic top', 'Midnight blue wrap'],
                'bottom': ['Plum faux leather skirt', 'Navy flared pants', 'Charcoal sequin shorts'],
                'accessories': ['Silver chandelier earrings', 'Navy strappy heels', 'Sapphire clutch'],
            },
        }
    },

    'neutral': {
        'male': {
            'casual': {
                'top': ['Grey marl tee', 'Dusty rose linen shirt', 'Sage green polo', 'Warm taupe sweatshirt', 'Muted teal shirt'],
                'bottom': ['Stone chinos', 'Grey-green trousers', 'Warm beige jeans', 'Taupe cargo pants', 'Grey slim jeans'],
                'accessories': ['Warm brown leather belt', 'White sneakers', 'Grey canvas tote', 'Silver watch'],
            },
            'formal': {
                'top': ['Warm grey suit', 'Taupe dress shirt', 'Soft white Oxford', 'Muted teal tie', 'Charcoal blazer'],
                'bottom': ['Warm grey trousers', 'Stone dress pants', 'Charcoal slacks', 'Beige suit pants'],
                'accessories': ['Warm grey Oxfords', 'Silver tie pin', 'Taupe leather belt', 'Grey briefcase'],
            },
            'wedding': {
                'top': ['Off-white sherwani with subtle embroidery', 'Stone bandhgala', 'Warm ivory kurta', 'Greige tuxedo'],
                'bottom': ['Beige churidar', 'Stone dress trousers', 'Warm cream jodhpuri pants'],
                'accessories': ['Antique silver mojari', 'Ivory silk pocket square', 'Silver-toned watch'],
            },
            'party': {
                'top': ['Gunmetal grey velvet blazer', 'Dusty rose slim shirt', 'Warm charcoal turtleneck', 'Muted teal satin shirt'],
                'bottom': ['Dark grey skinny jeans', 'Stone slim trousers', 'Warm taupe chinos'],
                'accessories': ['Grey suede Chelsea boots', 'Silver chain', 'Charcoal leather watch'],
            },
        },
        'female': {
            'casual': {
                'top': ['Dusty rose wrap top', 'Sage green blouse', 'Warm taupe cami', 'Muted teal tee', 'Soft grey off-shoulder'],
                'bottom': ['Stone wide-leg pants', 'Warm beige midi skirt', 'Grey linen shorts', 'Sage culottes', 'Taupe joggers'],
                'accessories': ['Mixed metal jewelry', 'Warm beige mules', 'Sage green tote', 'Antique silver bangles'],
            },
            'formal': {
                'top': ['Warm grey blazer dress', 'Dusty rose silk blouse', 'Stone tailored jacket', 'Soft teal wrap'],
                'bottom': ['Taupe wide-leg trousers', 'Warm grey pencil skirt', 'Muted sage A-line', 'Stone flared pants'],
                'accessories': ['Mixed metal earrings', 'Nude pumps', 'Stone leather bag', 'Silver-gold chain'],
            },
            'wedding': {
                'top': ['Warm ivory lehenga with silver and gold border', 'Taupe saree with rose gold zari', 'Muted rose anarkali'],
                'bottom': ['Stone sharara', 'Warm beige lehenga', 'Taupe drape saree'],
                'accessories': ['Mixed metal kundan set', 'Ivory potli bag', 'Nude juttis', 'Rose gold maang tikka'],
            },
            'party': {
                'top': ['Warm gunmetal sequin top', 'Dusty rose satin dress', 'Soft grey metallic blouse', 'Muted teal wrap'],
                'bottom': ['Charcoal faux leather skirt', 'Stone flared pants', 'Warm taupe sequin skirt'],
                'accessories': ['Mixed metal statement earrings', 'Nude block heels', 'Taupe clutch'],
            },
        }
    }
}

# ─────────────────────────────────────────────
#  WEATHER MODIFIERS
# ─────────────────────────────────────────────

WEATHER_MODIFIERS = {
    'hot': {
        'fabrics': ['linen', 'cotton', 'chambray', 'rayon', 'lightweight chiffon'],
        'tip': 'Opt for light, breathable fabrics. Loose silhouettes help airflow.',
        'avoid': 'Avoid dark heavy fabrics, polyester, and skin-tight fits.',
        'layers': 'Minimal layering. Choose sleeveless or short-sleeved options.',
    },
    'cold': {
        'fabrics': ['wool', 'cashmere', 'fleece', 'velvet', 'flannel', 'knit'],
        'tip': 'Layer strategically with thermal innerwear beneath your outfit.',
        'avoid': 'Avoid very thin fabrics without layering.',
        'layers': 'Great occasion for layering — try turtlenecks, coats, and scarves.',
    },
    'rainy': {
        'fabrics': ['quick-dry synthetic', 'waterproof fabric', 'nylon', 'coated cotton'],
        'tip': 'Choose water-resistant or quick-drying fabrics to stay comfortable.',
        'avoid': 'Avoid white, cream, or very light colors that show water stains.',
        'layers': 'A stylish waterproof jacket or trench coat is key.',
    },
    'moderate': {
        'fabrics': ['cotton', 'linen blend', 'light wool', 'jersey', 'satin'],
        'tip': 'Perfect conditions for most outfits. Focus on style over weather protection.',
        'avoid': 'No major restrictions — dress for the occasion.',
        'layers': 'Light cardigan or blazer works for temperature changes.',
    },
}

# ─────────────────────────────────────────────
#  FACE SHAPE STYLING TIPS
# ─────────────────────────────────────────────

FACE_SHAPE_TIPS = {
    'oval': [
        'Lucky you! Most styles and necklines work well for oval faces.',
        'V-necks, scoop necks, and square necklines are all flattering.',
        'Avoid oversized collars or very round necklines that may widen the face.',
        'Feel free to experiment with bold prints and patterns.',
    ],
    'round': [
        'Choose V-necklines or deep scoop necks to elongate the face.',
        'Vertical stripes and longer layered tops create a slimming effect.',
        'Avoid boat necks, turtlenecks, and round necklines.',
        'Structured blazers and longer jackets work excellently.',
    ],
    'square': [
        'Soften angular features with curved and scoop necklines.',
        'Cowl necks and draped tops create lovely softness.',
        'Avoid square necklines and harsh horizontal stripes.',
        'Flowy, feminine fabrics counterbalance the angular jawline beautifully.',
    ],
    'heart': [
        'Balance a wider forehead with V-necks and scoop necks.',
        'A-line skirts and wide-leg pants add volume to the lower half.',
        'Avoid halter necks or off-shoulders that add width to the shoulders.',
        'Boat necks and strapless tops work when you want to emphasize shoulders.',
    ],
    'diamond': [
        'Highlight your cheekbones with off-shoulder or boat-neck styles.',
        'Full skirts and wide-leg trousers balance narrow hips.',
        'Avoid very high necklines or very low V-necks.',
        'Embellished shoulders and statement sleeves suit this face shape.',
    ],
    'oblong': [
        'Create width with boat necks, cowl necks, and horizontal patterns.',
        'Turtlenecks and mock necks are especially flattering.',
        'Avoid V-necks and styles that elongate the face further.',
        'Wide-brimmed accessories draw the eye outward for balance.',
    ],
    'unknown': [
        'Focus on wearing what makes you feel confident and comfortable.',
        'Experiment with different necklines to discover your preferences.',
        'Good fit is the foundation of every great outfit.',
    ]
}

# ─────────────────────────────────────────────
#  INDIAN OUTFIT DATABASE
# ─────────────────────────────────────────────

INDIAN_OUTFITS = {
    'warm': {
        'female': ['Warm gold and orange silk saree', 'Terracotta Banarasi lehenga', 'Mustard yellow Anarkali with gold embroidery',
                   'Peach georgette saree with gold zari border', 'Copper tissue silk saree'],
        'male':   ['Ivory and gold sherwani', 'Saffron kurta with churidar', 'Terracotta linen kurta for casual wear',
                   'Gold embroidered bandhgala jacket', 'Mustard nehru jacket with white kurta'],
    },
    'cool': {
        'female': ['Royal blue Kanjivaram silk saree', 'Lavender lehenga with silver work', 'Deep navy anarkali with mirror embroidery',
                   'Sapphire blue georgette saree', 'Purple and silver tissue lehenga'],
        'male':   ['Navy blue sherwani with silver embroidery', 'Cobalt blue kurta with churidar', 'Midnight blue bandhgala',
                   'Steel blue silk kurta for weddings', 'Indigo Nehru jacket with white kurta'],
    },
    'neutral': {
        'female': ['Off-white and rose gold silk saree', 'Muted rose lehenga with antique gold work', 'Warm ivory anarkali with pastel embroidery',
                   'Dusty rose tissue saree', 'Stone grey and gold Kanjivaram saree'],
        'male':   ['Cream sherwani with subtle embroidery', 'Stone grey bandhgala for formal events', 'Warm ivory silk kurta',
                   'Taupe linen kurta with palazzo pants', 'Off-white jodhpuri suit'],
    }
}

# ─────────────────────────────────────────────
#  RECOMMENDATION ENGINE
# ─────────────────────────────────────────────

class RecommendationEngine:
    """Generate personalized outfit and color recommendations."""

    def generate(self, undertone: str, depth: str, gender: str,
                 occasion: str, weather: str, face_shape: str,
                 skin_confidence: float) -> dict:
        """
        Main entry point. Returns a fully populated recommendation dict.
        """
        # Normalize inputs
        undertone = undertone.lower() if undertone in ('warm', 'cool', 'neutral') else 'neutral'
        depth = depth.lower() if depth in ('light', 'medium', 'deep') else 'medium'
        gender = 'female' if gender.lower() == 'female' else 'male'
        occasion = occasion.lower() if occasion in ('casual', 'formal', 'wedding', 'party', 'business', 'date') else 'casual'
        weather = weather.lower() if weather in ('hot', 'cold', 'rainy', 'moderate') else 'moderate'
        face_shape = face_shape.lower() if face_shape in FACE_SHAPE_TIPS else 'unknown'

        # Map business/date to formal/party for outfit lookup
        outfit_occasion = occasion
        if occasion == 'business':
            outfit_occasion = 'formal'
        elif occasion == 'date':
            outfit_occasion = 'party'

        # 1. Color palette
        palette = COLOR_PALETTES.get(undertone, COLOR_PALETTES['neutral'])
        depth_palette = palette.get(depth, palette.get('medium', {}))
        recommended_colors = depth_palette.get('best', [])
        avoid_colors = depth_palette.get('avoid', [])

        # 2. Outfit combinations
        outfits = OUTFITS_DB.get(undertone, OUTFITS_DB['neutral'])
        gender_outfits = outfits.get(gender, outfits['male'])
        occasion_outfits = gender_outfits.get(outfit_occasion, gender_outfits['casual'])

        top_wear_options = occasion_outfits.get('top', [])
        bottom_wear_options = occasion_outfits.get('bottom', [])
        accessories_options = occasion_outfits.get('accessories', [])

        # 3. Build full outfit combinations (3–4 combos)
        full_outfits = self._build_outfit_combinations(
            top_wear_options, bottom_wear_options, accessories_options,
            recommended_colors, occasion, weather
        )

        # 4. Weather modifier
        weather_mod = WEATHER_MODIFIERS.get(weather, WEATHER_MODIFIERS['moderate'])

        # 5. Face shape tips
        styling_tips = FACE_SHAPE_TIPS.get(face_shape, FACE_SHAPE_TIPS['unknown'])

        # 6. Indian outfits
        indian_db = INDIAN_OUTFITS.get(undertone, INDIAN_OUTFITS['neutral'])
        indian = indian_db.get(gender, [])

        # 7. Seasonal tips
        seasonal_tips = self._seasonal_tips(undertone, depth)

        # 8. Confidence score
        confidence = self._compute_confidence(
            undertone, depth, occasion, skin_confidence
        )

        # 9. Makeup suggestions (for all, particularly relevant for female)
        makeup = self._makeup_suggestions(undertone, depth, occasion, gender)

        # 10. Summary
        summary = self._generate_summary(
            undertone, depth, face_shape, occasion, weather, confidence
        )

        return {
            'recommended_colors': recommended_colors,
            'avoid_colors': avoid_colors,
            'top_wear': top_wear_options[:5],
            'bottom_wear': bottom_wear_options[:4],
            'accessories': accessories_options[:5],
            'full_outfits': full_outfits,
            'indian_outfits': indian[:4],
            'weather_tips': weather_mod,
            'styling_tips': styling_tips,
            'seasonal_tips': seasonal_tips,
            'makeup_suggestions': makeup,
            'confidence_score': confidence,
            'summary': summary,
        }

    def _build_outfit_combinations(self, tops, bottoms, accessories,
                                   colors, occasion, weather) -> list:
        """Create 3–4 complete outfit pairings with color suggestions."""
        combos = []
        n = min(4, min(len(tops), len(bottoms)))
        if n == 0:
            return combos

        weather_mod = WEATHER_MODIFIERS.get(weather, WEATHER_MODIFIERS['moderate'])

        for i in range(n):
            top = tops[i]
            bottom = bottoms[i % len(bottoms)]
            acc = accessories[i % len(accessories)] if accessories else 'Classic watch'
            color = colors[i % len(colors)] if colors else {'name': 'Neutral Beige', 'hex': '#C9B99A', 'score': 80}

            layer_tip = weather_mod.get('layers', '')
            fabric_tip = weather_mod.get('fabrics', ['cotton'])[i % len(weather_mod.get('fabrics', ['cotton']))]

            combos.append({
                'outfit_number': i + 1,
                'top': top,
                'bottom': bottom,
                'accessory': acc,
                'accent_color': color,
                'fabric_suggestion': fabric_tip,
                'layer_tip': layer_tip,
                'occasion_label': occasion.capitalize(),
                'match_score': color.get('score', 80) - (i * 3),
            })

        return combos

    def _compute_confidence(self, undertone, depth, occasion, skin_conf) -> float:
        """
        Compute overall recommendation confidence.
        Factors: skin analysis confidence + undertone definitiveness + occasion match.
        """
        base = skin_conf * 0.5  # 0–50 from skin analysis

        undertone_bonus = {'warm': 18, 'cool': 16, 'neutral': 12}.get(undertone, 10)
        depth_bonus = {'deep': 10, 'medium': 8, 'light': 7}.get(depth, 7)
        occasion_bonus = {'wedding': 10, 'formal': 9, 'party': 8, 'casual': 7}.get(occasion, 7)

        total = base + undertone_bonus + depth_bonus + occasion_bonus
        # Clamp to [72, 97] range for realism
        return round(max(72.0, min(97.0, total)), 1)

    def _makeup_suggestions(self, undertone: str, depth: str, occasion: str, gender: str) -> dict:
        """
        Generate comprehensive makeup suggestions based on skin undertone, depth and occasion.
        Always included; most relevant for female users.
        """
        tone_data  = MAKEUP_DB.get(undertone, MAKEUP_DB['neutral'])
        depth_data = tone_data.get(depth, tone_data.get('medium', {}))
        occ_data   = OCCASION_MAKEUP.get(occasion, OCCASION_MAKEUP['casual'])

        return {
            'occasion_look':  occ_data,
            'foundation':     depth_data.get('foundation', {}),
            'blush':          depth_data.get('blush', {}),
            'lip':            depth_data.get('lip', {}),
            'eyeshadow':      depth_data.get('eyeshadow', {}),
            'highlight':      depth_data.get('highlight', {}),
            'contour':        depth_data.get('contour', {}),
            'nail':           depth_data.get('nail', {}),
            'undertone_label': undertone,
            'depth_label':     depth,
        }

    def _seasonal_tips(self, undertone, depth) -> str:
        tips = {
            'warm': (
                'Spring/Summer: Lean into coral, peach and warm yellows. '
                'Autumn/Winter: Rich earth tones — burnt sienna, chocolate and olive are your best friends. '
                'Avoid icy pastels in winter; choose warm-toned creams instead.'
            ),
            'cool': (
                'Spring/Summer: Fresh cool pinks, icy blues and mint greens are stunning. '
                'Autumn/Winter: Deep jewel tones — navy, sapphire, emerald and plum suit you beautifully. '
                'Avoid warm oranges and yellows regardless of season.'
            ),
            'neutral': (
                'You have the freedom to adapt to seasonal trends! '
                'Spring/Summer: Soft sage, dusty rose and warm taupe work beautifully. '
                'Autumn/Winter: Rich muted tones like warm charcoal, stone and muted teal are ideal. '
                'Avoid very saturated neons that can overwhelm your balanced undertone.'
            ),
        }
        return tips.get(undertone, tips['neutral'])

    def _generate_summary(self, undertone, depth, face_shape, occasion, weather, confidence) -> str:
        undertone_desc = {
            'warm': 'warm golden undertones',
            'cool': 'cool rosy/bluish undertones',
            'neutral': 'beautifully balanced neutral undertones',
        }.get(undertone, 'unique undertones')

        depth_desc = {
            'light': 'a light and luminous complexion',
            'medium': 'a medium-toned complexion',
            'deep': 'a rich deep complexion',
        }.get(depth, 'complexion')

        face_part = f' Your {face_shape} face shape suits certain necklines and silhouettes best.' if face_shape != 'unknown' else ''

        return (
            f"Your analysis reveals {depth_desc} with {undertone_desc}. "
            f"The color palette and outfits have been curated specifically for your skin profile "
            f"to ensure maximum harmony and vibrancy.{face_part} "
            f"These recommendations are tailored for a {occasion} occasion in {weather} weather "
            f"with an {confidence}% confidence match to your unique profile."
        )
