"""
Japan Knife Makers Database — Individual Page Generator
Run: python generate_pages.py
Output: items/ フォルダに [slug].html を30件生成
"""

import json, os, re

# ── スラグ生成 ──
def slugify(name):
    name = re.sub(r'\(.*?\)', '', name)
    name = name.lower().strip()
    name = re.sub(r'[^a-z0-9\s-]', '', name)
    name = re.sub(r'\s+', '-', name)
    name = re.sub(r'-+', '-', name).strip('-')
    return name

# ── 星評価HTML ──
def stars_html(rating):
    return ''.join(
        f'<span class="star">&#9733;</span>' if i < rating else '<span class="star empty">&#9733;</span>'
        for i in range(5)
    )

# ── 価格帯ラベル ──
PRICE_LABEL = {
    'budget':  'Budget (under $100)',
    'mid':     'Mid-range ($100–$300)',
    'high':    'High-end ($300–$600)',
    'premium': 'Premium ($600+)',
}

# ── 産地説明 ──
REGION_DESC = {
    'Sakai':   'Sakai (Osaka Prefecture) has been Japan\'s knife capital for over 600 years. Blades here are produced through a strict division of labor among specialist smiths, sharpeners, and handle-makers — resulting in unrivaled single-bevel precision. The city is home to some of Japan\'s most celebrated knife artisans, and Sakai knives are prized by professional chefs around the world for their thin geometry and superior edge quality.',
    'Echizen': 'Echizen (Fukui Prefecture) is home to Takefu Knife Village, a cooperative of master smiths who preserve traditional forging while embracing modern steels. Known for innovative Damascus patterns and laser-thin grinds, Echizen has produced some of Japan\'s most internationally recognized bladesmiths. The region\'s smiths are celebrated for combining centuries-old forging techniques with cutting-edge steel alloys.',
    'Seki':    'Seki (Gifu Prefecture) is Japan\'s largest knife-producing city and one of the world\'s three great blade centers alongside Solingen, Germany and Sheffield, England. Seki excels in high-volume precision and stainless steel technology, making it the home of many of Japan\'s most accessible and widely distributed knife brands. The city has been producing blades since the 13th century.',
    'Tosa':    'Tosa (Kochi Prefecture) follows the tradition of "jiyuu-tanzo" — free-form forging that adapts to each order. Tosa smiths are celebrated for functional, no-nonsense blades with excellent reactive carbon steel. The region\'s knives are known for outstanding value and performance, making Tosa one of the most popular origins for enthusiasts seeking quality Japanese carbon steel at accessible prices.',
    'Sanjo':   'Sanjo (Niigata Prefecture) produces the Echigo Sanjo Uchi Hamono, a designated Traditional Craft. The region is known for durable, handmade tools and houses some of Japan\'s best value-oriented knife brands. Sanjo\'s blade-making tradition extends back centuries, and the region continues to innovate with modern materials while honoring its craft heritage.',
    'Miki':    'Miki (Hyogo Prefecture) has a 500-year history of blade-making known as Banshu Hamono. The region produces kitchen knives, garden tools, and craft blades with a focus on everyday practicality. Miki knives are valued for their durability and honest craftsmanship, representing a different but equally important strand of Japan\'s rich blade-making heritage.',
    'Niigata': 'Niigata Prefecture\'s blade-making tradition spans centuries, from samurai sword production to modern kitchen knives. Home to several innovative makers blending heritage techniques with contemporary steels, Niigata represents one of Japan\'s most exciting regional knife-making scenes. The prefecture\'s long winters and artisan culture have fostered generations of skilled metalworkers.',
    'Tsubame-Sanjo': 'Tsubame-Sanjo (Niigata Prefecture) is one of Japan\'s great metalworking districts, spanning the neighbouring cities of Tsubame and Sanjo. Sanjo is known for its Echigo Sanjo Uchi Hamono (a designated Traditional Craft) while Tsubame is famed for metal fabrication and finishing. Together the area produces durable, well-finished tools and some of Japan\'s best value-oriented kitchen knife brands, combining centuries-old craft with modern materials.',
    'Hirosaki': 'Hirosaki (Aomori Prefecture), in the Tsugaru region of northern Japan, carries a long tradition of sword- and tool-making. The area\'s smiths adapted their metallurgical heritage to kitchen knives in the modern era, and today Hirosaki is best known internationally for distinctive Damascus work. The region represents a northern strand of Japan\'s blade-making culture, distinct from the better-known western centres.',
    'Multi-region': 'Some of the best-known names in Japanese knives are brands or houses rather than a single forge in one place. Instead of forging in-house, they commission and finish blades made by specialist smiths across several of Japan\'s knife-making regions — Sakai, Tosa, Seki, Echizen and beyond. This model lets a brand offer a wide, consistent range, though the actual forging location varies from one model to the next.',
}

# ── 鋼材説明 ──
STEEL_DESC = {
    'Aogami Super': 'Aogami Super (Blue Super Steel) is widely regarded as one of the finest carbon steels available for kitchen knives. It contains added tungsten and molybdenum, giving it exceptional edge retention and the ability to take an extremely sharp edge. Aogami Super is a favorite of serious enthusiasts who appreciate reactive carbon steels and are willing to perform proper care and maintenance.',
    'Aogami #1': 'Aogami #1 (Blue Steel #1) is a high-carbon tool steel known for its exceptional hardness and ability to take a razor-sharp edge. It contains chromium and tungsten additions for improved wear resistance. Aogami #1 is prized by professional Japanese chefs for single-bevel knives like Yanagiba and Deba, where precision sharpening and edge quality are paramount.',
    'Aogami #2': 'Aogami #2 (Blue Steel #2) is the most widely used blue paper steel in Japanese knife-making. It offers an excellent balance of sharpness, edge retention, and ease of sharpening. Slightly more forgiving than Aogami #1, it is the steel of choice for many traditional Sakai and Echizen smiths. Knives in Aogami #2 develop a beautiful patina over time.',
    'Shirogami #1': 'Shirogami #1 (White Steel #1) is the purest form of high-carbon steel used in Japanese knives, containing very few alloying elements. This purity allows it to reach extreme hardness and take the sharpest possible edge, but it requires more careful maintenance. Shirogami #1 is considered the benchmark steel for traditional Japanese knife-making and is favored by master smiths.',
    'Shirogami #2': 'Shirogami #2 (White Steel #2) is slightly softer than Shirogami #1, making it more durable and easier to sharpen while still achieving excellent sharpness. It is the entry point into traditional Japanese carbon steel and a popular choice for both professional chefs and home cooks who want to experience authentic Japanese blade performance.',
    'Shirogami': 'Shirogami (White Steel) is the classic high-carbon steel of Japanese knife-making. It sharpens exceptionally easily, takes a very fine edge, and has a long history in Japanese bladesmithing. White steel knives require drying and occasional oiling to prevent rust, but reward proper care with outstanding cutting performance.',
    'R2/SG2': 'R2/SG2 (also called Super Gold 2) is a premium powder metallurgy stainless steel developed in Japan. It achieves hardness levels of 62–65 HRC, offering exceptional edge retention and corrosion resistance in a single package. R2/SG2 is a modern marvel — it holds an edge like a carbon steel but resists rust like stainless, making it ideal for professional kitchens.',
    'VG-10': 'VG-10 is a high-quality Japanese stainless steel developed specifically for kitchen knives. It contains cobalt for added hardness and excellent edge retention. VG-10 is one of the most popular knife steels in the world, offering an excellent balance of sharpness, corrosion resistance, and ease of maintenance. It is the choice of many premium Japanese brands.',
    'ZDP-189': 'ZDP-189 is one of the hardest stainless steels available, capable of reaching 67–69 HRC. Developed by Hitachi, it offers extraordinary edge retention and the ability to achieve an exceptionally fine edge. Knives in ZDP-189 are prized by collectors and serious enthusiasts, though the extreme hardness requires careful use to avoid chipping.',
    'HAP40': 'HAP40 is a high-speed tool steel offering exceptional hardness (65–68 HRC) and wear resistance. Originally developed for industrial cutting tools, it was adopted by Japanese knife-makers for its extraordinary edge retention. HAP40 knives are considered among the highest-performing kitchen knives available, holding an edge far longer than most other steels.',
    'Damascus': 'Damascus steel in modern Japanese knife-making refers to knives made from multiple layers of steel folded and welded together, creating a distinctive layered pattern on the blade. Beyond its visual appeal, Damascus construction can combine the properties of different steels. Japanese Damascus knives are prized both as functional tools and as works of art.',
    'SG2': 'SG2 (Super Gold 2) is Takefu Special Steel\'s premier powder metallurgy stainless steel. It achieves 62–65 HRC hardness with excellent edge retention and corrosion resistance. SG2 is the steel of choice for many of Japan\'s top bladesmiths who want modern performance characteristics without compromising on cutting ability.',
    'Ginsan (Silver #3)': 'Ginsan (Silver Paper #3, also called Gin-san or Gingami #3) is a semi-stainless steel that bridges the gap between traditional carbon steel and modern stainless. It takes an edge nearly as sharp as white steel but has significantly better rust resistance. Ginsan is increasingly popular among professional chefs who want traditional performance with reduced maintenance.',
    'Iron-clad': 'Iron-clad construction involves cladding a hard carbon steel core with softer iron. This technique protects the high-carbon core while providing a tough, durable exterior. The iron cladding develops a natural patina over time, while the core retains its superior edge. Iron-clad knives are traditional in style and beloved by enthusiasts who appreciate the aesthetic of natural aging.',
}

# ── 包丁種類説明 ──
KNIFE_TYPE_DESC = {
    'Gyuto': 'the Japanese chef\'s knife, suitable for meat, fish, and vegetables',
    'Yanagiba': 'the long, single-bevel sashimi knife essential for Japanese cuisine',
    'Deba': 'the heavy-duty fish butchering knife designed for breaking down whole fish',
    'Santoku': 'the versatile three-virtue knife excelling at meat, fish, and vegetables',
    'Nakiri': 'the double-bevel vegetable cleaver prized for clean, precise cuts',
    'Petty': 'the compact utility knife for detail work and small tasks',
    'Bunka': 'the multi-purpose knife with a distinctive reverse-tanto tip',
    'Sujihiki': 'the slicing knife ideal for carving roasts and fillets',
    'Usuba': 'the thin, single-bevel vegetable knife used in traditional Japanese cooking',
    'Kiritsuke': 'the all-purpose single-bevel knife, traditionally a mark of the head chef',
}

# ── 鍛冶師経歴 ──
BIOGRAPHY = {
    "Yu Kurosaki": "Yu Kurosaki trained at Takefu Knife Village in Echizen under Hiroshi Kato before establishing his own forge, Kurosaki Hamono, becoming independent in 2014. In 2019 he was certified a Traditional Craftsman (Dento Kogeishi), a government title awarded to artisans who preserve Japan's cultural heritage. <a href=\"https://www.knivesandstones.com.au/pages/craftsman/yu-kurosaki\" target=\"_blank\" rel=\"noopener\">[source]</a> Kurosaki is known for his distinctive hammered (tsuchime) finishes and hand-engraved ornate blade patterns — including the FUJIN (Wind God) and SENKO (Flash) designs. His knives feature unusually tall blade heights, ultra-thin grinds, and hard steels. Limited-run series often sell out within hours of release.\n\nHis primary steel is Aogami Super, a blue carbon steel containing tungsten and molybdenum. Kurosaki also works in R2/SG2, a powder metallurgy stainless steel with good corrosion resistance, and ZDP-189. Each steel choice represents a different balance of edge performance and maintenance requirements.\n\nThe forge's signature series are FUJIN, SENKO, and SHIZUKU. FUJIN knives are named for the Shinto wind god, with tsuchime textures and tall blade heights. The SENKO (Flash) series has finely hand-engraved patterns and ultra-thin edge geometry. Both Wa and Western handle options are available.",
    "Yoshimi Kato": "Yoshimi Kato is the son of Hiroshi Kato, one of Takefu Knife Village's founding masters. Having grown up in the forge, Yoshimi took over Kato Hamono in 2017, continuing his father's multi-layer Damascus forging methods while developing his own aesthetic. His knives are known for thin grinds, clean heat treatment, and Damascus patterns in Aogami Super and SG2.\n\nHis work spans two primary steel directions. The Aogami Super Damascus line is multi-layer carbon steel with a reactive surface that develops a working patina over time. The R2/SG2 Nashiji series uses a pear-skin surface texture over powder stainless steel, delivering near-carbon cutting performance with stainless convenience.\n\nSignature series include the Super Blue Damascus Gyuto and the Nashiji SG2 line, known for its subdued elegance and easy maintenance. Handles are typically Wa-style in quality hardwoods. Yoshimi Kato knives are handmade by a second-generation smith in the Echizen knife-making village, yet remain accessible enough that serious enthusiasts can realistically acquire one.",
    "Hideo Kitaoka": "Hideo Kitaoka is a traditional blacksmith and a founding member of Takefu Knife Village, specializing in single-bevel knives — the Yanagiba, Deba, and Usuba that define professional Japanese cooking. Kitaoka works exclusively in traditional white and blue steel (Shirogami and Aogami), hand-finishing every blade in his Echizen workshop. At his forge every stage of production is done by hand.\n\nHis Shirogami #1 blades represent the purest high-carbon steel in Japanese knife-making — minimally alloyed and capable of taking a very fine edge. His Aogami #1 work adds chromium and tungsten for improved wear resistance, making it the preferred steel for heavy-duty fish work in Deba applications.\n\nThe signature Yanagiba in Shirogami #1 has a geometry, balance, and edge-holding ability refined over years of iteration. The Deba in Aogami #1 is used by chefs who break down whole fish daily. Each knife is individually inspected and finished by Kitaoka himself.",
    "Takeshi Saji": "Takeshi Saji is the third-generation smith of Saji Hamono, a forge founded in 1916, and was an early member of Takefu Knife Village. (The village's cooperative workshop opened in 1993; its predecessor study group dates to 1973.) He pioneered the use of rainbow Damascus — applying controlled heat to create natural color gradients in layered steel patterns.\n\nHis primary steel work centers on R2/SG2 powder stainless steel. The rainbow Damascus construction involves forge-welding multiple layers of steel then applying controlled heat oxidation to the surface, creating color gradients — golds, blues, purples — that are unique to each blade. VG-10 serves as the core for his more accessible Black Damascus series.\n\nSignature series include the R2 Rainbow Damascus Gyuto and the VG-10 Black Damascus Santoku. The Rainbow Damascus Nakiri combines Saji's surface treatment with the clean-cutting geometry of a dedicated vegetable knife. Both Wa and Western handle options are available, crafted from natural hardwoods and stabilized materials.",
    "Katsushige Anryu": "Katsushige Anryu's workshop dates to 1873, and he was an early member of Takefu Knife Village. He has since retired, with his nephew Takumi Ikeda continuing the forge. He is known for his signature copper-clad Damascus construction, in which a reactive copper layer is forge-welded into the cladding, creating a warm earth-toned texture. Anryu's knives are forged in traditional carbon steel (Aogami #2 and Shirogami) at accessible prices for handmade Echizen work.\n\nThe copper-clad construction is Anryu's most distinctive technical contribution. By incorporating copper into the forge-welded cladding, the exterior develops a warm, slightly oxidized appearance that changes with use — no two knives age identically. The Aogami #2 core is the most widely used blue paper steel in Japanese knife-making, offering good sharpness with good toughness and relative ease of sharpening. Shirogami #2 versions are also available for those wanting the classic Japanese white steel experience.\n\nThe Copper Clad Damascus Gyuto delivers Takefu Village craftsmanship at an accessible price, and matching Nakiri and Santoku are also made. Handles are traditional Wa-style in magnolia or ho wood.",
    "Takamura Hamono": "Takamura Hamono is a family workshop in Echizen, founded in 1945 by Isamu Takamura (born 1910) and now led by the third generation, Koichi Takamura (art name Terukazu). <a href=\"https://www.knivesandstones.com.au/pages/maker/takamura-hamono-seisakujo\" target=\"_blank\" rel=\"noopener\">[source]</a> The forge is best known for its R2/SG2 Migaki series — a knife combining a very thin grind with SG2 powder steel. Takamura also works in a proprietary steel called HSPS. Takamura knives remain relatively accessible in price.\n\nThe R2/SG2 Migaki Gyuto is the workshop's best-known knife. SG2 is a powder metallurgy stainless steel with good edge retention and corrosion resistance — suited to professional kitchens where both performance and convenience are required. The Migaki (mirror-polished) finish shows the geometry: the grind is very thin. HSPS is Takamura's proprietary high-speed powder steel.\n\nThe workshop also produces knives in VG-10, offering the same thin Takamura geometry at more accessible prices — an introduction for chefs new to Japanese knives. Both Wa and Western handles are available, and the forge is located in Echizen.",
    "Nao Yamamoto": "Nao Yamamoto trained under the late Masami Azai before establishing his own forge. His iron-clad carbon steel knives are made in the traditional Echizen style. Yamamoto specializes in Aogami Super and Shirogami #1 blades clad in soft iron — a construction that develops a protective patina over time. His knives are characterized by clean geometry, precise heat treatment, and octagonal Wa handles.\n\nThe iron-clad construction is central to Yamamoto's approach. By encasing a high-carbon steel core in soft, reactive iron rather than stainless steel, the exterior develops a natural patina that protects the blade from deep oxidation. The Aogami Super core offers good edge retention, while Shirogami #1 is the purest high-carbon steel in Japanese knife-making.\n\nThe Iron Clad Aogami Super Gyuto is Yamamoto's signature knife. The Nakiri and smaller utility knives follow the same principles, with octagonal Wa handles in Japanese magnolia or walnut.",
    "Shungo Ogata": "Shungo Ogata's knives are known for clean geometry, fit and finish, and a polished aesthetic. Sources describe him differently — some retailers present him as a sharpener and finisher, others as a bladesmith who trained for seven years under Shiro Kamo in Echizen. <a href=\"https://www.chefknivestogo.com/shungoknives.html\" target=\"_blank\" rel=\"noopener\">[source]</a> He works primarily in R2/SG2 and Aogami Super.\n\nThe mirror polish (Migaki) finish lets the geometry be seen clearly, and Ogata's grinds are even and refined. The Aogami Super Tsuchime line offers a hammered surface texture that provides food-release benefits alongside the edge performance of carbon steel.\n\nThe SG2 Mirror Polish Gyuto is Ogata's signature knife. The Aogami Super Bunka has a distinctive reverse-tanto tip and hammered finish. Petty knives in R2/SG2 complete the range, offering Ogata's geometry in a compact size for detail work. Handles are Wa-style in quality hardwoods.",
    "Makoto Kurosaki": "Makoto Kurosaki is the older brother of Yu Kurosaki and works primarily as a sharpener and finisher at Yoshimi Kato's Echizen workshop — he should not be confused with his brother's Kurosaki Hamono forge. Knives carrying his name are offered at accessible prices across Aogami Super, SG2, and VG-10. His Gyuto knives have clean geometry, thin grinds, and attractive handle pairings.\n\nWorking alongside his younger brother Yu Kurosaki in Echizen, Makoto has developed a distinct voice. His SG2 knives are priced more accessibly than comparable Echizen output. The Aogami Super Bunka combines Aogami Super's edge performance with the Bunka's distinctive tip geometry.\n\nWa handles in Japanese hardwoods are standard, occasionally paired with octagonal ho wood for a traditional aesthetic.",
    "Sakai Takayuki": "Sakai Takayuki was established in 1932 and works with Sakai craftsmen, including Itsuo Doi and sharpeners from the Yamatsuka family. The brand produces a wide range — from entry-level everyday knives to professional single-bevel tools. Their Ginga series uses Swedish steel.\n\nThe Ginga series is made from Swedish Sandvik stainless steel, combining thinness, hardness, and edge retention with low-maintenance stainless convenience. The 45-Layer Damascus VG-10 series offers a layered Damascus appearance over a VG-10 core. The Itsuo Doi collaboration produces limited single-bevel Yanagiba and Deba knives combining Doi's heat treatment with Sakai Takayuki's distribution reach.\n\nSakai Takayuki maintains the traditional Sakai division of labor — separate specialists for forging, sharpening, and handle fitting. The brand offers authentic Sakai production, wide availability, and pricing that spans every budget tier.",
    "Itsuo Doi": "Itsuo Doi is the son of Keijiro Doi. Itsuo carries on his father's tradition of forging at unusually low temperatures — a technique producing a tighter grain structure in the steel. His Yanagiba and Deba knives in Aogami #2 are used by professional sushi and kaiseki chefs. Doi's blades are produced in very limited quantities, and acquiring one often requires patience.\n\nThe low-temperature forging technique inherited from Keijiro Doi is the defining characteristic of their work. By forging below conventional temperatures, the steel's grain structure remains tighter and more uniform. Aogami #2 is the primary steel, containing chromium and tungsten for improved wear resistance. Shirogami #1 is also used for Yanagiba work.\n\nThe Yanagiba's single-bevel geometry, hand-ground to exacting specifications, cuts sashimi with a pull stroke that minimizes cell disruption. The Deba, used for breaking down whole fish, has a heavier profile.",
    "Yasuhiro Hirakawa (Sasuke)": "Yasuhiro Hirakawa is the fifth-generation head of the Sasuke forge, a Sakai workshop founded in 1867. He produces both knives and scissors, a combination once common in traditional Sakai that has nearly vanished due to specialization. Hirakawa's blades are individually forged and finished using techniques passed down through generations. He makes Yanagiba and Deba knives in Aogami #1 and Shirogami, as well as scissor-and-knife combinations.\n\nThe Aogami #1 steel used in Hirakawa's Yanagiba knives is a high-carbon steel requiring precise temperature control, with chromium and tungsten additions for wear resistance — suited to single-bevel knives for professional sushi preparation. Shirogami options offer a slightly softer alternative with a different sharpening character.\n\nThe Yanagiba reflects generations of family knowledge, used by professional sushi chefs as a primary tool for slicing sashimi. The scissor-and-knife combination pieces are available from a maker who maintains both traditions.",
    "Satoshi Nakagawa": "Satoshi Nakagawa trained under Kenichi Shiraki before establishing Nakagawa Hamono in Sakai, where he makes traditional single-bevel knives. His Yanagiba and Deba blades in Aogami #2 and Shirogami #2 are known for heat treatment consistency and fit and finish.\n\nAogami #2 is his primary steel — the most widely used blue paper steel in Japanese knife-making, offering sharpness, edge retention, and ease of sharpening. Shirogami #2 provides a slightly softer alternative that sharpens with ease, for chefs who sharpen daily. Both steels develop a working patina over time.\n\nThe Yanagiba is known for its heat treatment consistency. The Kiritsuke, a single-bevel all-purpose knife traditionally reserved for head chefs, shows Nakagawa's work across different geometries. The Deba in Shirogami #2 is an accessible entry point to Sakai single-bevel craftsmanship.",
    "Sakai Kikumori": "Sakai Kikumori is a Sakai brand, made by Kawamura Hamono Co. (founded 1926, according to retailer information), producing both traditional Japanese and Western-style knives. Working within Sakai's traditional division of labor — collaborating with specialist smiths, sharpeners, and handle-makers — Kikumori offers a Nihonko carbon steel series and a range of Gyuto. It sits in a middle ground: serious enough for professionals, accessible enough for dedicated home cooks.\n\nThe Nihonko (Japanese steel) carbon series uses traditional high-carbon steel processed by Sakai's specialist craftsmen — forged, shaped, and sharpened by separate artisans. The Aogami #1 Yanagiba is the brand's premium single-bevel offering. The NK Stainless Gyuto provides low-maintenance performance within the same framework.\n\nThe traditional Sakai division of labor that Kikumori maintains keeps each step with a dedicated specialist: the forging specialist on steel, the sharpener on edge geometry, the handle craftsman on fit and finish.",
    "Konosuke": "Konosuke is a boutique Sakai brand, launched in 2006 by Kaneshige Hamono (founded 1932). The brand is known for very thin grinds combined with proprietary stainless steel formulations (HD2 and GS+) that achieve near-carbon-steel sharpness with less maintenance. The Fujiyama series is a premium line using traditional Sakai white steel construction. Long waiting lists for popular models are common.\n\nHD2 is Konosuke's proprietary semi-stainless steel, achieving carbon-level sharpness with better rust resistance than pure carbon steel — between traditional carbon steel and fully stainless alloys. GS+ offers similar characteristics with refined properties. The Fujiyama series is built on traditional Sakai white steel (Shirogami) construction.\n\nProduction quantities remain deliberately limited — Konosuke hand-finishes and inspects at every stage. Acquiring specific models, especially in Fujiyama white steel, often requires patience.",
    "Jikko (Sakai Jikko)": "Jikko Cutlery was established in 1901 and offers an accessible, authentic Sakai experience for international visitors and buyers. The brand makes genuine Sakai knives at entry to mid-range prices. Jikko's Sakai shop offers knife-sharpening experiences and forge visits — a rarity among Sakai producers — and the brand has an English-friendly website.\n\nThe Honkasumi Yanagiba in Aogami #2 is Jikko's classic professional offering — a Sakai single-bevel sashimi knife produced through the traditional division of labor, at a price accessible to developing professionals and serious home cooks. The VG-10 Gyuto and Santoku series bring Sakai production to double-bevel Western-influenced shapes, with VG-10's cobalt-enhanced hardness providing edge retention and corrosion resistance.\n\nJikko's workshop-visit and sharpening-experience programs have introduced many international visitors to Sakai knife-making — something most Sakai producers do not offer. Combined with English product descriptions, this makes Jikko a good entry point for anyone wanting to connect with Sakai's tradition.",
    "Ichimonji Mitsuhide": "Ichimonji Mitsuhide is a retailer and producer of Sakai knives, run by Ichimonji Kitchenware Co. (founded 1953) and based in Osaka City, with a comprehensive English-language knife website. Working with multiple Sakai smiths, the brand offers a range from professional single-bevel knives to Western-influenced stainless options. Their Mizu Yaki (water-quench) line uses traditional quenching techniques. Ichimonji's physical store on Osaka's Sennichimae Doguyasuji ('kitchen tool street') is visitable and staffed with knowledgeable staff.\n\nThe Mizu Yaki (water-quench) technique is the specialty of Ichimonji's premium line. Traditional water quenching — submerging a heated blade rapidly in water rather than oil — creates a harder, more brittle steel structure requiring skill to control. Applied to Aogami steel, the result is a Yanagiba or Deba with distinctive edge qualities. Water-quenched knives are produced in smaller quantities.\n\nThe Honyaki (full-hardened) Kiritsuke is Ichimonji's most technically demanding product: a single-steel, single-bevel knife hardened throughout its body rather than using a softer cladding. Honyaki is a demanding type in Japanese knife-making — demanding to produce and to maintain — with an edge quality that only carbon-steel monosteel can achieve.",
    "MAC Knife": "MAC Knife's knives are manufactured in Seki, while the company itself is headquartered in Osaka (its founding is given as 1964 or 1965 depending on the source). It is a widely sold Japanese knife brand in North America, used in professional kitchens and culinary schools. The brand's blades are thin and lightweight. The Pro series and Chef's series are used in restaurant kitchens and taught in culinary programs in the United States. MAC's Western-style handles suit chefs transitioning from European blades.\n\nMAC's proprietary steel blend is a high-carbon, high-molybdenum stainless alloy, harder than typical German kitchen knives while staying within a range where maintenance is straightforward. The thin blade geometry is closer to Japanese standards than European. The Pro Series MSK-65 (8.5-inch Gyuto) is widely used by culinary students and restaurant professionals seeking Japanese-style performance with a Western handle.\n\nThe Chef's series provides an entry tier at lower price points, while the Superior Series adds bread knives and utility blades. MAC knives are produced to consistent specifications, which matters in high-volume professional kitchens.",
    "Miyabi (by Zwilling)": "Miyabi was launched in 2004 through a collaboration between Zwilling J.A. Henckels and Japan's Seki knife-making tradition. Made in Seki using Japanese blade-making techniques — including ice-hardening and hand-honing — combined with German quality control standards, the result combines Japanese thinness and hardness with the consistency of German manufacturing. The 5000MCD Birchwood and Kaizen II series in SG2/R2 have been popular among home cooks seeking premium Japanese performance with a Western aesthetic.\n\nThe Friodur ice-hardening process is applied to Miyabi's SG2 and R2 cores. SG2 powder stainless steel offers edge retention and corrosion resistance for restaurant and home kitchen use. The 100-layer Damascus cladding on the 5000MCD provides contrast between the performance core and a tougher exterior. VG-10 cores in the Kaizen II line deliver performance at a more accessible price.\n\nThe 5000MCD Birchwood series — SG2 core, 100-layer Damascus, and a birchwood handle — is a well-known Miyabi knife within the Zwilling distribution network. Miyabi is available in department stores and kitchen specialty shops worldwide. For home cooks upgrading from European knives without changing handle ergonomics, Miyabi is a familiar option.",
    "Kai Group (Shun / Kershaw)": "Kai Corporation was founded in 1908 in Seki and is a large, internationally known knife manufacturer. The Shun brand is a widely recognized Japanese knife label in the United States, stocked in major department stores and cooking supply chains. Shun Classic and Shun Premier offer an entry to Japanese knife ownership for Western consumers, combining Damascus aesthetics with VG-10 and VG-MAX cores. The Shun Kaji and limited special editions use SG2 steel and more traditional construction.\n\nVG-MAX, Kai's proprietary steel developed from VG-10, forms the core of most Shun knives. It adds tungsten and cobalt over VG-10, with a finer grain structure that allows a sharp initial edge. The 68-layer Damascus cladding provides aesthetic appeal and reduces friction during cutting. For the Kaji series, SG2 powder metallurgy stainless steel is used.\n\nShun Classic — the brand's bestselling knife — has introduced many North American home cooks to Japanese knife ownership. Its Western handle shape combined with Japanese blade geometry and VG-MAX steel bridges the two traditions. Kai/Shun is available through major retailers internationally.",
    "Tojiro": "Tojiro (Fujitora) was established in 1953 in Tsubame, Niigata, and is a widely recommended knife brand for beginners and professionals. The DP Cobalt series — VG-10 core, clad in softer stainless, Western handle — offers cutting performance at accessible prices.\n\nThe DP Cobalt series uses VG-10 as its core — a Japanese stainless steel containing cobalt for additional hardness. The softer stainless cladding protects the core during heavy use while keeping the knife easy to maintain. Triple-rivet Western handles provide familiar ergonomics for chefs transitioning from European knives. The F-808 8.2-inch Gyuto is a frequently cited beginner Japanese knife.\n\nThe Senkou series adds a hammered tsuchime finish, improved handle materials, and refined geometry, while the traditional Shirogami Gyuto introduces carbon steel at accessible prices. For professional kitchens equipping entire teams, Tojiro offers Japanese manufacturing and VG-10 performance at prices that allow purchasing tools across an entire brigade.",
    "Tamahagane": "Tamahagane is a brand made in Tsubame, Niigata by Kataoka & Co. (established 1968), named after the traditional steel used in Japanese swords. The brand's signature offering is its 3-layer San Mai construction, in which a high-carbon core is clad between layers of stainless steel, combining the edge of carbon with improved resistance and easier maintenance. The Tsubame series features hammered finishes and Wa handles.\n\nThe San Mai (three-layer) construction balances cutting performance with durability and maintenance. A hard high-carbon steel core provides sharpness and edge retention, while outer stainless layers protect the core during lateral stress and reduce corrosion on non-cutting parts. This construction is common in traditional Japanese sword-making.\n\nThe Tsubame series, named after a city in Niigata Prefecture with a long metalwork tradition, is the flagship line. Hammered tsuchime finishes provide visual distinction and food-release benefits — the indentations create air pockets that reduce suction during cutting. Wa handles in natural hardwoods complete the package. The San Mai Sujihiki and Nakiri extend the range.",
    "Nigara Hamono": "Nigara Hamono is a Hirosaki (Aomori) forge whose roots lie in roughly 350 years of Tsugaru sword-making tradition; the present company was established in 1949. <a href=\"https://nigara.thebase.in/about\" target=\"_blank\" rel=\"noopener\">[source]</a> The forge moved from swords to kitchen knives in the modern era. Nigara is known for its Anmon (twisted) Damascus patterns, in which steel layers are twisted during forging to create a spiral texture on the blade surface. It works in Aogami Super and SG2.\n\nThe Anmon (twisted) Damascus technique is Nigara's defining contribution. During forge-welding, bundles of layered steel are twisted before being flattened, creating a spiral grain pattern that appears after etching. The effect is distinctive and technically demanding to execute consistently. Aogami Super forms the core of many Nigara knives; SG2 powder steel provides a corrosion-resistant option.\n\nThe Anmon Twisted Damascus Gyuto showcases the pattern alongside modern steel. The Aogami Super Tsuchime Bunka and SG2 Damascus Kiritsuke extend the range.",
    "Hokiyama": "Hokiyama Hamono, founded in 1919 in Kami City (Tosa-Yamada), Kochi, is a Tosa brand producing thin-ground, reactive carbon steel knives. The two flagship lines — Sakon and Hamokyu — combine traditional Aogami carbon steel with the Tosa tradition of jiyuu-tanzo (free-form forging). The Ginsan (Silver #3) option is a semi-stainless alternative that keeps much of carbon steel's sharpness with less maintenance.\n\nThe Tosa tradition of jiyuu-tanzo, or free-form forging, lets smiths adapt technique to each piece rather than following rigid specifications. In Hokiyama's hands this produces thin grinds and consistent heat treatment in the Sakon series. Aogami #2 steel is the primary choice for the Sakon line. The Ginsan (Silver #3) option takes an edge approaching carbon steel while resisting rust better.\n\nThe Sakon Aogami #2 Gyuto is a carbon-steel option for enthusiasts exploring carbon steel for the first time. The Hamokyu Ginsan series serves kitchens where carbon steel maintenance is impractical. The Nakiri completes the range.",
    "Hatsukokoro": "Hatsukokoro is a brand founded in 2019 and based in Amagasaki, Hyogo. Rather than forging in-house, it collaborates with smiths across several of Japan's knife-making regions to produce knives with refined geometry, Wa handles, and attention to fit and finish. Their Komorebi series in Aogami Super and Shirogami #1 offerings are sold to professional chefs and collectors. Hatsukokoro pairs a performance-and-value focus with a clean aesthetic.\n\nThe Komorebi series — named after the Japanese word for sunlight filtering through leaves — is Hatsukokoro's best-known line, with an Aogami Super core. The series emphasizes handle pairing and blade geometry. Shirogami #1 offerings provide the purest high-carbon steel experience for those exploring white steel.\n\nThe stainless-clad carbon steel range adds convenience — a high-carbon cutting core protected by stainless outer layers reduces maintenance while keeping most of the edge performance. This construction is popular with professional chefs and home cooks who want carbon-steel performance without a full carbon-steel maintenance routine.",
    "Harukaze": "Harukaze is a house brand exclusive to U.S. retailer Chef Knives To Go, with blades produced in Tosa (and some VG-10 models in Sakai). It specializes in Ginsan (Silver Steel #3) — a semi-stainless steel that approaches carbon steel sharpness while being more rust-resistant, which is practical in commercial kitchens. Harukaze knives have thin grinds, clean Wa handles, and an unfussy aesthetic.\n\nGinsan (Gingami #3, also called Silver Paper #3) is the steel that defines Harukaze. It contains enough chromium for better corrosion resistance than pure carbon steels like Aogami or Shirogami, while its carbon content allows sharpening to carbon-steel sharpness levels. Ginsan occupies a middle ground — not as reactive as pure carbon, not as maintenance-free as fully stainless. Harukaze's Ginsan is forged in the Tosa free-form tradition.\n\nThe Ginsan Gyuto is the core product, suited to daily use. The Aogami #2 alternative is for those wanting full carbon-steel reactivity, while the Ginsan Petty covers detail work.",
    "Tsunehisa": "Tsunehisa is a budget-friendly house brand started in 2015 by Shibata Knives (Takayuki Shibata, based in Fukuyama, Hiroshima), with blades made in Sakai, Tosa, Seki and elsewhere. It is often recommended as an entry point for those wanting to try Japanese carbon steel without a large financial commitment. Tsunehisa knives in Aogami #2 are typically under $100. They lack the refined finish of higher-tier makers, but are sharp, functional, and authentic.\n\nAogami #2 (Blue Steel #2) is the primary steel for Tsunehisa's most popular series, with the sharpening ease that makes blue steel forgiving for beginners. The Migaki (mirror-polished) finish option gives the budget Gyuto a clean, polished look. The Tsuchime (hammered) Santoku adds surface texture and food-release benefits.\n\nThe Ginsan option brings semi-stainless performance to the budget tier. Tsunehisa is often suggested, alongside Tojiro DP, as a starting point for trying Japanese carbon steel.",
    "Chikamasa": "Chikamasa Co., Ltd. (Kabushiki-gaisha Chikamasa) is based in Sakai, Osaka Prefecture. The brand specializes in garden and craft knives alongside kitchen knives, and is particularly known for its fluorine-coated blades — a practical coating that reduces friction during cutting and improves food release. Chikamasa's kitchen knives represent the accessible end of the price spectrum, with a commitment to functional, honest blade-making that makes them a reliable choice for utility-focused users.\n\nThe fluorine (PTFE) coating applied to Chikamasa's blade line provides a measurable practical benefit: reduced friction during cutting means less effort required for repetitive tasks, and improved food release means less sticking and dragging. While the coating is not indefinite — it will wear with use and sharpening — it adds meaningful value for everyday kitchen and garden use. The underlying steel is stainless, providing low-maintenance convenience appropriate for the brand's utility-focused positioning.\n\nChikamasa's kitchen knife range sits at entry-level pricing, making it accessible to buyers not yet ready to invest in premium Japanese blades. The brand's real strength is in its garden knife and utility blade categories, where the fluorine coating's friction-reducing properties are particularly valuable for repetitive agricultural cutting tasks. For buyers who need honest, functional knives at accessible prices, Chikamasa represents a dependable choice.",
    "Misono": "Misono was founded in 1935 in Seki and is an established Western-handle Japanese knife brand for professional kitchens. The Misono UX10 — a Gyuto in Swedish Sandvik stainless steel with a slim Western handle — is widely used for Japanese-style professional knives in Western kitchen environments. Misono knives have been used by Japanese sushi restaurants in America and Europe for many years.\n\nThe UX10 series uses Swedish Sandvik steel — a high-carbon stainless produced in Sweden for cutting-tool applications. It achieves better edge retention than typical German kitchen knives while remaining in a range where daily touch-up on a honing rod is effective. The slim Western handle — narrower and lighter than European equivalents — accommodates both Western and pinch grips.\n\nThe 440 Series is an accessible entry point in quality stainless at a lower price, while the Dragon Series adds blade engraving. Both Western and Japanese (Wa) handle options have been introduced across different series. Misono has a long presence in professional kitchens worldwide.",
    "Ryusen": "Ryusen Hamono has produced knives in Echizen since 1952 and is known for bold steel choices and Damascus aesthetics. The flagship HAP40 Blazen series uses a high-speed tool steel with long edge retention, for demanding professional use. The Bonten Unryu (Cloud Dragon) Damascus series is a visually distinctive knife line. Ryusen experiments with exotic steels and bold aesthetics.\n\nHAP40 is Ryusen's best-known steel. Originally an industrial high-speed tool steel, it produces edge retention exceeding conventional kitchen knife steels. The tradeoff is increased brittleness: HAP40 knives reward careful cutting technique and proper board use, and chefs who adapt find the edge-holding ability long-lasting. The SRS-15 powder stainless steel offers extreme hardness with better corrosion resistance.\n\nThe Bonten Unryu 'Cloud Dragon' Damascus series is Ryusen's visual signature — a flowing, cloud-like Damascus pattern created through control of layering and etching, making each blade's surface unique.",
}

# ── 代表シリーズ ──
SIGNATURE_KNIVES = {
    "Yu Kurosaki": [
        {"name": "FUJIN Series (Gyuto)", "desc": "Kurosaki's signature hammered-pattern series with wind-god engraving. Aogami Super or ZDP-189 core with explosive tsuchime texture and extraordinary edge retention."},
        {"name": "SENKO Series", "desc": "Flash-themed line with finely hand-engraved blade designs. Renowned for ultra-thin edge geometry and excellent food release properties."},
        {"name": "SHIZUKU Series", "desc": "Droplet-pattern collection showcasing Kurosaki's refined hand-engraving alongside powder steel cores in R2/SG2."},
    ],
    "Yoshimi Kato": [
        {"name": "Super Blue Damascus Gyuto", "desc": "Multi-layer Damascus in Aogami Super. Continues Hiroshi Kato's signature layered forging tradition with a laser-thin grind that defines Echizen craftsmanship."},
        {"name": "R2 Nashiji Series", "desc": "Pear-skin (nashiji) surface finish over SG2 core — beautiful, functional, and low-maintenance. A favorite among professional chefs."},
        {"name": "Aogami Super Tsuchime", "desc": "Hammered carbon steel with stunning visual texture, excellent food release, and the reactive carbon edge performance collectors prize."},
    ],
    "Hideo Kitaoka": [
        {"name": "Wa Yanagiba (Shirogami #1)", "desc": "Single-bevel sashimi knife considered a benchmark by professional sushi chefs. Every detail hand-finished to traditional Sakai standards."},
        {"name": "Wa Deba (Aogami #1)", "desc": "Heavy fish-butchering knife used by top Japanese chefs for breaking down whole fish with precision and power."},
        {"name": "Kiritsuke Yanagiba", "desc": "Hybrid single-bevel knife — traditionally the mark of the head chef — forged to Kitaoka's exacting standards in premium blue steel."},
    ],
    "Takeshi Saji": [
        {"name": "R2 Rainbow Damascus Gyuto", "desc": "Saji's most celebrated work: SG2 core with rainbow-heat-treated layered Damascus cladding. Each blade is uniquely colored by natural heat oxidation."},
        {"name": "VG-10 Black Damascus Santoku", "desc": "Multi-layer VG-10 Damascus with dramatic black finish — striking visual aesthetics at an accessible mid-range price."},
        {"name": "Rainbow Damascus Nakiri", "desc": "Vegetable cleaver with Saji's full rainbow Damascus surface — visually extraordinary and excellent for clean cuts."},
    ],
    "Katsushige Anryu": [
        {"name": "Copper Clad Damascus Gyuto", "desc": "Signature construction with copper incorporated into the forge-welded cladding, producing a warm, unique visual texture unmatched among Echizen makers."},
        {"name": "Aogami #2 Tsuchime Santoku", "desc": "Hammered blue steel Santoku at an accessible price — frequently cited as one of the best-value handmade Japanese knives available."},
        {"name": "Copper Clad Nakiri", "desc": "Vegetable knife in Anryu's distinctive copper-clad style — excellent performance for dedicated vegetable prep with beautiful aesthetics."},
    ],
    "Takamura Hamono": [
        {"name": "R2 Migaki Gyuto", "desc": "Mirror-polished SG2 Gyuto with ultra-thin grind hardened to 64 HRC. Consistently rated one of the finest cutting-performance knives at its price point."},
        {"name": "HSPS Gyuto", "desc": "Proprietary high-speed powder steel offering extreme hardness and edge retention. A performance benchmark for professional chef applications."},
        {"name": "VG-10 Migaki Gyuto", "desc": "Entry-level Takamura in VG-10 — the same ultra-thin grind philosophy at a more accessible price, ideal for chefs new to Japanese knives."},
    ],
    "Nao Yamamoto": [
        {"name": "Iron Clad Aogami Super Gyuto", "desc": "Carbon steel core clad in reactive iron — develops a beautiful protective patina over time while maintaining superb edge quality and a reactive cutting feel."},
        {"name": "Shirogami #1 Gyuto", "desc": "Pure white steel Gyuto with Yamamoto's signature clean geometry, octagonal handle, and the exceptional sharpness of premium white steel."},
        {"name": "Iron Clad Nakiri", "desc": "Vegetable cleaver in Yamamoto's iron-clad construction — a beautiful everyday cooking companion that improves with use and care."},
    ],
    "Shungo Ogata": [
        {"name": "SG2 Mirror Polish Gyuto", "desc": "Powder steel with mirror finish — clean, refined aesthetics combined with excellent SG2 cutting performance at a competitive price."},
        {"name": "Aogami Super Tsuchime Bunka", "desc": "Hammered carbon steel Bunka with distinctive reverse-tanto tip. A collector favorite for its visual appeal and outstanding edge performance."},
        {"name": "R2 Petty", "desc": "Compact utility knife in SG2 — precise, sharp, and refined for detail work in professional and home kitchens."},
    ],
    "Makoto Kurosaki": [
        {"name": "SG2 Gyuto", "desc": "Clean, well-executed SG2 Gyuto with excellent fit and finish. A popular entry point into the Kurosaki family's work at an accessible price."},
        {"name": "Aogami Super Bunka", "desc": "Carbon steel Bunka with striking aesthetic and outstanding cutting performance — the knife that first caught international attention."},
        {"name": "VG-10 Damascus Sujihiki", "desc": "Slicing knife with beautiful Damascus patterning — ideal for carving and slicing proteins with precision."},
    ],
    "Sakai Takayuki": [
        {"name": "Ginga Series (Swedish Steel Gyuto)", "desc": "Professional workhorse in Swedish stainless. Used in top restaurants across Japan. Exceptional edge retention and a reliable first choice for working chefs."},
        {"name": "45-Layer Damascus Gyuto", "desc": "Multi-layer Damascus construction over VG-10 core — stunning visual aesthetics with genuine Sakai performance heritage."},
        {"name": "Itsuo Doi Aogami #2 Yanagiba", "desc": "Single-bevel sashimi knife forged by master Itsuo Doi for the Sakai Takayuki brand — restaurant-grade quality at a more accessible price."},
    ],
    "Itsuo Doi": [
        {"name": "Aogami #2 Yanagiba", "desc": "Doi's signature single-bevel sashimi knife, forged at low temperatures for superior steel structure. Used by Japan's top sushi chefs as their primary cutting tool."},
        {"name": "Aogami #2 Deba", "desc": "Heavy fish knife forged to the same low-temperature standard. An essential professional tool for breaking down whole fish with precision."},
        {"name": "Shirogami #1 Gyuto", "desc": "Double-bevel chef's knife in pure white steel — an exceptional carbon steel cutting tool representing the pinnacle of Sakai double-bevel craft."},
    ],
    "Yasuhiro Hirakawa (Sasuke)": [
        {"name": "Aogami #1 Yanagiba", "desc": "Fifth-generation craftsmanship applied to the classic single-bevel sashimi knife. Museum-level quality with generations of family forging knowledge in every blade."},
        {"name": "Aogami #2 Deba", "desc": "Traditional fish knife forged to Hirakawa's meticulous heritage standards — a collector's piece that functions as a working professional tool."},
        {"name": "Scissor-Knife Combination", "desc": "An extraordinary collector piece — one of the last craftsmen in Japan producing both scissors and knives in the traditional Sakai manner simultaneously."},
    ],
    "Satoshi Nakagawa": [
        {"name": "Aogami #2 Yanagiba", "desc": "Nakagawa's flagship single-bevel sashimi knife — praised for exceptional heat treatment consistency and clean geometry by professional sushi chefs."},
        {"name": "Shirogami #2 Deba", "desc": "White steel fish knife with Nakagawa's characteristic clean geometry and fine polish — a reliable professional tool with exceptional edge quality."},
        {"name": "Aogami #2 Kiritsuke", "desc": "All-purpose single-bevel knife in traditional Sakai style — traditionally the mark of the head chef, now a prized collector's piece."},
    ],
    "Sakai Kikumori": [
        {"name": "Nihonko Carbon Series", "desc": "Traditional carbon steel line offering authentic Sakai performance at accessible prices — an honest entry point into Sakai's knife-making heritage."},
        {"name": "NK Stainless Gyuto", "desc": "Professional-grade stainless Gyuto in Sakai's double-bevel tradition — reliable, sharp, and crafted with the attention to detail Sakai is known for."},
        {"name": "Aogami #1 Yanagiba", "desc": "High-end single-bevel sashimi knife using premium blue steel core — for professional chefs who demand the finest cutting edge in traditional Japanese cuisine."},
    ],
    "Konosuke": [
        {"name": "Fujiyama White #2 Gyuto", "desc": "Konosuke's premium line using traditional Sakai white steel construction. Ultra-thin grind and extraordinary sharpness — a benchmark in the enthusiast community."},
        {"name": "HD2 Gyuto", "desc": "Proprietary stainless steel achieving near-carbon sharpness. A cult-favorite among knife enthusiasts worldwide, often on extended wait lists."},
        {"name": "GS+ Petty", "desc": "Premium stainless compact utility knife — among the finest detail knives available at its price, pairing Konosuke's thin grind with a convenient size."},
    ],
    "Jikko (Sakai Jikko)": [
        {"name": "Honkasumi Aogami #2 Yanagiba", "desc": "Traditional Sakai-forged single-bevel sashimi knife — an authentic entry into professional Japanese knife use at a fair price."},
        {"name": "VG-10 Gyuto Series", "desc": "Stainless double-bevel line offering authentic Sakai quality at mid-range prices — ideal for home cooks wanting to upgrade to Japanese knives."},
        {"name": "Santoku (Aogami #2)", "desc": "Versatile carbon steel kitchen knife — an excellent everyday tool from a genuine Sakai producer with a long history."},
    ],
    "Ichimonji Mitsuhide": [
        {"name": "Mizu Yaki Aogami Yanagiba", "desc": "Water-quenched single-bevel sashimi knife using traditional hardening technique for superior edge quality and steel structure."},
        {"name": "Honyaki Kiritsuke", "desc": "Full-hardened (honyaki) single-bevel kiritsuke — an extremely rare and technically demanding construction for the most serious collectors."},
        {"name": "Shirogami #1 Deba", "desc": "Traditional Sakai fish knife in premium white steel — for professional chefs demanding precision in fish breakdown and butchery."},
    ],
    "MAC Knife": [
        {"name": "Pro Series MSK-65 Gyuto (8.5\")", "desc": "MAC's most popular professional knife — thin, light, and used in culinary schools and restaurant kitchens worldwide. The quintessential Japanese knife for Western chefs."},
        {"name": "Chef's Series HB-85 Bread Knife", "desc": "Valued by professionals for reliable serration and excellent edge retention. Widely used alongside the Pro Gyuto in professional kitchen environments."},
        {"name": "Superior Series Santoku", "desc": "Entry-level MAC line — outstanding value with the same thin Japanese blade geometry at lower prices, ideal for home cooks."},
    ],
    "Miyabi (by Zwilling)": [
        {"name": "5000MCD Birchwood (SG2)", "desc": "Miyabi's flagship: SG2 core, 100-layer Damascus, birchwood handle. Ice-hardened to 63 HRC. Visually stunning and high-performing."},
        {"name": "Kaizen II (VG-10 Damascus)", "desc": "65-layer Damascus over VG-10 core — an excellent balance of visual appeal and cutting performance at a competitive price."},
        {"name": "6000MCT Artisan (SG2)", "desc": "Hand-honed SG2 with traditional Micarta handle. Combines Japanese technique with accessible Seki manufacturing for premium home kitchen use."},
    ],
    "Kai Group (Shun / Kershaw)": [
        {"name": "Shun Classic Gyuto (VG-MAX)", "desc": "The entry point to premium Shun. VG-MAX core, 68-layer Damascus, PakkaWood handle. America's best-selling Japanese-style kitchen knife."},
        {"name": "Shun Premier Nakiri (VG-MAX)", "desc": "Hammered tsuchime finish with VG-MAX core and walnut-finished PakkaWood handle. Elegant aesthetics for dedicated vegetable work."},
        {"name": "Shun Kaji Gyuto (SG2)", "desc": "Premium Shun line in SG2 powder steel — the highest-performance option in the Kai lineup for serious cooks and collectors."},
    ],
    "Tojiro": [
        {"name": "DP Cobalt Gyuto F-808 (8.2\")", "desc": "The most recommended beginner Japanese knife in the world. VG-10 core, triple-rivet Western handle, professional performance at an unbeatable price."},
        {"name": "Senkou Hammered Gyuto", "desc": "Premium Tojiro line with hammered tsuchime finish and improved handle materials — a significant upgrade at a still-reasonable mid-range price."},
        {"name": "Shirogami Gyuto (Traditional Series)", "desc": "Authentic white steel carbon option from Tojiro — traditional performance at an accessible price, introducing carbon steel to new enthusiasts."},
    ],
    "Tamahagane": [
        {"name": "Tsubame San Mai Gyuto", "desc": "Tsubame series flagship: high-carbon steel core clad in stainless for the best of both materials — sharpness of carbon, ease of stainless."},
        {"name": "Tsubame Hammered Santoku", "desc": "Three-layer San Mai construction with distinctive hammered surface texture — beautiful and functional for everyday cooking."},
        {"name": "San Mai Sujihiki", "desc": "Slicing knife in Tamahagane's signature San Mai construction — excellent for carving roasts and slicing proteins with precision."},
    ],
    "Nigara Hamono": [
        {"name": "Anmon Twisted Damascus Gyuto", "desc": "Signature twisted Damascus pattern created by twisting steel layers during forging. Visually extraordinary — a direct link to the forge's centuries-old sword-making heritage."},
        {"name": "Aogami Super Tsuchime Bunka", "desc": "Carbon steel Bunka with hammered finish — functional and visually striking, showcasing Nigara's centuries of metallurgical knowledge."},
        {"name": "SG2 Damascus Kiritsuke", "desc": "Powder steel head chef's knife with layered Damascus aesthetic from a forge rooted in Hirosaki's sword-making tradition."},
    ],
    "Hokiyama": [
        {"name": "Sakon Aogami #2 Gyuto", "desc": "Hokiyama's flagship carbon steel line — thin grinds and excellent edge quality at Tosa value pricing. Consistently praised for performance-to-price ratio."},
        {"name": "Hamokyu Ginsan Gyuto", "desc": "Semi-stainless Ginsan option delivering near-carbon performance with significantly reduced maintenance — ideal for busy professional kitchens."},
        {"name": "Sakon Nakiri", "desc": "Vegetable cleaver in Hokiyama's Tosa carbon steel tradition — clean cuts and honest performance for dedicated vegetable prep."},
    ],
    "Hatsukokoro": [
        {"name": "Komorebi Aogami Super Gyuto", "desc": "'Dappled Light' series — Hatsukokoro's signature line combining superb Aogami Super heat treatment with refined aesthetics and clean Wa handle pairing."},
        {"name": "Shirogami #1 Tsuchime Nakiri", "desc": "Pure white steel vegetable knife with hammered finish — exceptional edge quality and visual appeal for dedicated vegetable work."},
        {"name": "Stainless-Clad Santoku", "desc": "Carbon steel core with stainless cladding — high performance with added rust resistance for everyday use without sacrifice of cutting quality."},
    ],
    "Harukaze": [
        {"name": "Ginsan Gyuto", "desc": "Harukaze's core product: semi-stainless Silver #3 Gyuto with thin Tosa grind and practical Wa handle. The professional's low-maintenance everyday knife."},
        {"name": "Aogami #2 Gyuto", "desc": "Blue steel alternative for those wanting reactive carbon steel performance from Harukaze's thin Tosa geometry."},
        {"name": "Ginsan Petty", "desc": "Compact utility knife in Silver #3 — a practical, low-maintenance detail knife for precision work in professional and home kitchens."},
    ],
    "Tsunehisa": [
        {"name": "Aogami #2 Migaki Gyuto", "desc": "Mirror-finish carbon steel Gyuto — Tsunehisa's most recommended model for first-time Japanese knife buyers wanting authentic carbon steel at entry prices."},
        {"name": "Aogami #2 Tsuchime Santoku", "desc": "Hammered finish Santoku at budget price — authentic carbon steel performance with visual texture at an unbeatable price point."},
        {"name": "Ginsan Gyuto", "desc": "Semi-stainless option for buyers wanting Tsunehisa quality and Tosa forging with less maintenance than pure carbon steel."},
    ],
    "Chikamasa": [
        {"name": "B-500SF Fluorine Gyuto", "desc": "Kitchen knife with fluorine coating for reduced friction and easy food release. An entry-level Japanese kitchen knife at an accessible price."},
        {"name": "Garden Knife Series (B-300)", "desc": "Utility and garden knives — the brand's core specialty alongside kitchen cutlery."},
        {"name": "Stainless Kitchen Series", "desc": "Everyday stainless kitchen knives — functional, durable, and honestly priced."},
    ],
    "Misono": [
        {"name": "UX10 Gyuto (Swedish Sandvik Steel)", "desc": "The gold standard for Western-handle Japanese knives. Used by sushi chefs worldwide. Slim, precise, extremely durable — a lifelong knife for serious professionals."},
        {"name": "440 Series Gyuto", "desc": "Entry-level Misono in high-quality stainless steel — the same slim Japanese geometry and professional feel at a more accessible price."},
        {"name": "Dragon Stainless Gyuto", "desc": "Premium Misono series with iconic dragon engraving on the blade. Swedish steel with beautiful blade road geometry and collector appeal."},
    ],
    "Ryusen": [
        {"name": "Blazen Series (HAP40 Steel)", "desc": "HAP40 high-speed tool steel at 67–68 HRC — extraordinary edge retention for the most demanding professional use. Among the hardest production kitchen knives available."},
        {"name": "Bonten Unryu 'Cloud Dragon' Damascus", "desc": "'Cloud Dragon' Damascus pattern — among the most visually dramatic and recognized knife designs in the Japanese market for collectors."},
        {"name": "SRS-15 Gyuto", "desc": "Exotic powder stainless steel offering extreme hardness and corrosion resistance — Ryusen's commitment to the frontier of steel technology in kitchen knives."},
    ],
}

# ── 購入先リンク ──
RETAILER_LINKS = {
    "Yu Kurosaki": [
        {"name": "Kurosaki Official Store", "url": "https://kurosaki-knife.com/", "note": "Official online shop"},
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/collections/yu-kurosaki", "note": "Canada / USA"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/yukurosaki.html", "note": "USA"},
        {"name": "Seisuke Knife", "url": "https://us.seisukeknife.com/collections/yu-kurosaki", "note": "Japan-based"},
    ],
    "Yoshimi Kato": [
        {"name": "Takefu Knife Village", "url": "https://en.takefu-knifevillage.jp/", "note": "Official Takefu Village shop"},
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/collections/yoshimi-kato", "note": "Canada / USA"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/yoshimikato.html", "note": "USA"},
    ],
    "Hideo Kitaoka": [
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/collections/hideo-kitaoka", "note": "Primary international retailer"},
        {"name": "Japanese Chef's Knife", "url": "https://japanesechefsknife.com/collections/hideo-kitaoka", "note": "Specialist Japan knife store"},
        {"name": "Tokushu Knife", "url": "https://tokushuknife.com/collections/hideo-kitaoka", "note": "USA curated selection"},
    ],
    "Takeshi Saji": [
        {"name": "Japanese Chef's Knife", "url": "https://japanesechefsknife.com/collections/takeshi-saji", "note": "Primary international retailer"},
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/collections/takeshi-saji", "note": "Canada / USA"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/takeshisaji.html", "note": "USA"},
    ],
    "Katsushige Anryu": [
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/blogs/articles/blacksmith-profile-katsushige-anryu", "note": "Profile + shop"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/katsushigeanryu.html", "note": "USA"},
        {"name": "Seisuke Knife", "url": "https://us.seisukeknife.com/collections/anryu", "note": "Japan-based"},
    ],
    "Takamura Hamono": [
        {"name": "Takamura Official", "url": "https://takamuraknife.com/", "note": "Official website"},
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/collections/takamura", "note": "Canada / USA"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/takamura.html", "note": "USA"},
    ],
    "Nao Yamamoto": [
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/collections/nao-yamamoto", "note": "Primary international retailer"},
        {"name": "Tokushu Knife", "url": "https://tokushuknife.com/collections/nao-yamamoto", "note": "USA curated"},
        {"name": "Seisuke Knife", "url": "https://us.seisukeknife.com/collections/nao-yamamoto", "note": "Japan-based"},
    ],
    "Shungo Ogata": [
        {"name": "Seisuke Knife", "url": "https://us.seisukeknife.com/collections/shungo-ogata", "note": "Primary international retailer"},
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/collections/shungo-ogata", "note": "Canada / USA"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/shungo-ogata.html", "note": "USA"},
    ],
    "Makoto Kurosaki": [
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/collections/makoto-kurosaki", "note": "Primary international retailer"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/makoto-kurosaki.html", "note": "USA"},
        {"name": "Seisuke Knife", "url": "https://us.seisukeknife.com/collections/makoto-kurosaki", "note": "Japan-based"},
    ],
    "Sakai Takayuki": [
        {"name": "Hocho-Knife.com", "url": "https://www.hocho-knife.com/sakai-takayuki/", "note": "Official international store"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/sakai-takayuki.html", "note": "USA"},
        {"name": "Korin", "url": "https://www.korin.com/Japanese-Knives-Sakai-Takayuki", "note": "USA Japanese culinary specialist"},
    ],
    "Itsuo Doi": [
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/collections/itsuo-doi", "note": "Primary international retailer"},
        {"name": "Korin", "url": "https://www.korin.com/Japanese-Knives-Itsuo-Doi", "note": "USA Japanese specialist"},
        {"name": "Seisuke Knife", "url": "https://us.seisukeknife.com/collections/itsuo-doi", "note": "Japan-based"},
    ],
    "Yasuhiro Hirakawa (Sasuke)": [
        {"name": "Sasuke Official", "url": "http://sasuke-smith.com/English_version/e-about-sasuke.html", "note": "Official workshop website"},
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/collections/sasuke", "note": "Canada / USA"},
        {"name": "Tokushu Knife", "url": "https://tokushuknife.com/collections/sasuke", "note": "USA curated"},
    ],
    "Satoshi Nakagawa": [
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/collections/satoshi-nakagawa", "note": "Primary international retailer"},
        {"name": "Seisuke Knife", "url": "https://us.seisukeknife.com/collections/satoshi-nakagawa", "note": "Japan-based"},
        {"name": "Tokushu Knife", "url": "https://tokushuknife.com/collections/satoshi-nakagawa", "note": "USA"},
    ],
    "Sakai Kikumori": [
        {"name": "Kikumori Official", "url": "https://www.kikumori.co.jp/", "note": "Official website"},
        {"name": "Hocho-Knife.com", "url": "https://www.hocho-knife.com/sakai-kikumori/", "note": "International Sakai specialist"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/sakai-kikumori.html", "note": "USA"},
    ],
    "Konosuke": [
        {"name": "Konosuke Official", "url": "https://konosukeknives.com/", "note": "Official Konosuke store (US-based)"},
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/collections/konosuke", "note": "Canada / USA"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/konosuke.html", "note": "USA"},
    ],
    "Jikko (Sakai Jikko)": [
        {"name": "Jikko Official", "url": "https://jikkocutlery.com/", "note": "Official Jikko store — English available"},
        {"name": "Hocho-Knife.com", "url": "https://www.hocho-knife.com/jikko/", "note": "Sakai specialist"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/jikko.html", "note": "USA"},
    ],
    "Ichimonji Mitsuhide": [
        {"name": "Ichimonji Mitsuhide Official", "url": "https://global.ichimonji.co.jp/", "note": "Official English global store"},
        {"name": "Hocho-Knife.com", "url": "https://www.hocho-knife.com/ichimonji-mitsuhide/", "note": "Sakai specialist"},
        {"name": "Korin", "url": "https://www.korin.com/Japanese-Knives", "note": "USA Japanese culinary specialist"},
    ],
    "MAC Knife": [
        {"name": "MAC Official", "url": "https://macknife.com/", "note": "Official MAC website (USA)"},
        {"name": "Cutlery and More", "url": "https://www.cutleryandmore.com/mac-knives", "note": "USA knife retailer"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/macknives.html", "note": "USA"},
    ],
    "Miyabi (by Zwilling)": [
        {"name": "Miyabi Official", "url": "https://www.miyabi-knives.com/", "note": "Official Miyabi website"},
        {"name": "Cutlery and More", "url": "https://www.cutleryandmore.com/miyabi", "note": "USA retailer"},
        {"name": "Williams Sonoma", "url": "https://www.williams-sonoma.com/shop/cutlery/miyabi/", "note": "Available at Williams Sonoma"},
    ],
    "Kai Group (Shun / Kershaw)": [
        {"name": "Shun Official", "url": "https://www.shuncutlery.com/", "note": "Official Shun website (USA)"},
        {"name": "Cutlery and More", "url": "https://www.cutleryandmore.com/shun", "note": "USA knife retailer"},
        {"name": "Williams Sonoma", "url": "https://www.williams-sonoma.com/shop/cutlery/shun/", "note": "Available at Williams Sonoma"},
    ],
    "Tojiro": [
        {"name": "Tojiro Official", "url": "https://tojiro.net/en/", "note": "Official website — English"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/tojiro.html", "note": "USA — wide selection"},
        {"name": "Korin", "url": "https://www.korin.com/Japanese-Knives-Tojiro", "note": "USA Japanese culinary specialist"},
    ],
    "Tamahagane": [
        {"name": "Tamahagane Official", "url": "https://tamahagane.jp/en/", "note": "Official website — English"},
        {"name": "Cutlery and More", "url": "https://www.cutleryandmore.com/tamahagane", "note": "USA retailer"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/tamahagane.html", "note": "USA"},
    ],
    "Nigara Hamono": [
        {"name": "Nigara Official", "url": "https://nigaraknives.com/", "note": "Official Nigara English store"},
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/collections/nigara", "note": "Canada / USA"},
        {"name": "Seisuke Knife", "url": "https://us.seisukeknife.com/collections/nigara-hamono", "note": "Japan-based"},
    ],
    "Hokiyama": [
        {"name": "Hokiyama Official", "url": "https://www.hokiyama.com/", "note": "Official website"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/hokiyama.html", "note": "USA"},
        {"name": "Tokushu Knife", "url": "https://tokushuknife.com/collections/hokiyama", "note": "USA curated"},
    ],
    "Hatsukokoro": [
        {"name": "Cutlery and More", "url": "https://cutleryandmore.com/collections/hatsukokoro", "note": "USA primary retailer"},
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/collections/hatsukokoro", "note": "Canada / USA"},
        {"name": "Tokushu Knife", "url": "https://tokushuknife.com/collections/hatsukokoro", "note": "USA curated"},
    ],
    "Harukaze": [
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/habl2kn.html", "note": "USA primary retailer"},
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/collections/harukaze", "note": "Canada / USA"},
        {"name": "Tokushu Knife", "url": "https://tokushuknife.com/collections/harukaze", "note": "USA curated"},
    ],
    "Tsunehisa": [
        {"name": "Tokushu Knife", "url": "https://tokushuknife.com/collections/tsunehisa-1", "note": "Primary international retailer"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/tsunehisa.html", "note": "USA"},
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/collections/tsunehisa", "note": "Canada / USA"},
    ],
    "Chikamasa": [
        {"name": "Chikamasa Official", "url": "https://chikamasa.co.jp/", "note": "Official website (Japanese)"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/chikamasa.html", "note": "USA"},
        {"name": "Amazon", "url": "https://www.amazon.com/s?k=Chikamasa+knife", "note": "Widely available online"},
    ],
    "Misono": [
        {"name": "Misono Official", "url": "https://misonoknife.com/", "note": "Official English website"},
        {"name": "Korin", "url": "https://www.korin.com/Japanese-Knives-Misono", "note": "USA Japanese culinary specialist"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/misono.html", "note": "USA"},
    ],
    "Ryusen": [
        {"name": "Ryusen Official", "url": "https://www.ryusen-japan.com/", "note": "Official website"},
        {"name": "Chef Knives To Go", "url": "https://www.chefknivestogo.com/ryusen.html", "note": "USA"},
        {"name": "Knifewear", "url": "https://knifewear.com/en-us/collections/ryusen", "note": "Canada / USA"},
    ],
}

# ── About本文：各社固有の説明のみ（定型段落は廃止。詳細はBiographyセクションへ） ──
def generate_rich_content(maker):
    return f'<p class="description-text">{maker["description"]}</p>'


# ── 鋼材ガイドの関連ブログリンク（各ページで一般説明を繰り返さない） ──
def steel_guide_links(steels):
    links = []
    if any(s in ('Aogami Super', 'R2/SG2', 'SG2') for s in steels):
        links.append(('../blog/aogami-super-vs-sg2.html', 'Aogami Super vs R2/SG2'))
    if any(('Shirogami' in s) or ('Aogami' in s) for s in steels):
        links.append(('../blog/white-steel-vs-blue-steel.html', 'White Steel vs Blue Steel'))
    if not links:
        return ''
    anchors = ' and '.join(f'<a href="{u}">{t}</a>' for u, t in links)
    return (f'<p class="steel-guide-link" style="font-size:.88rem;color:var(--muted);margin-top:14px">'
            f'New to these steels? See our guide{"s" if len(links) > 1 else ""}: {anchors}.</p>')

# ── 個別ページHTMLテンプレート ──
def build_page(maker, all_makers, slug):
    related = [m for m in all_makers
               if m['region'] == maker['region'] and m['id'] != maker['id']][:3]

    specialty_pills = ''.join(
        f'<span class="pill">{s}</span>' for s in maker['specialtyTypes']
    )
    steel_pills = ''.join(
        f'<span class="pill steel">{s}</span>' for s in maker['steelTypes']
    )
    tag_spans = ''.join(
        f'<span class="tag">{t.replace("-"," ")}</span>' for t in maker['tags']
    )
    stars = stars_html(maker['rating'])
    price_label = PRICE_LABEL.get(maker['priceRange'], '')
    region_desc = REGION_DESC.get(maker['region'], '')
    founded_html = f'<div class="spec-item"><span class="spec-label">Founded</span><span class="spec-val">{maker["foundedYear"]}</span></div>' if maker.get('foundedYear') else ''
    visit_html = ''
    if maker.get('workshopExperience'):
        visit_html = '<div class="visit-badge exp">Workshop / Experience Available</div>'
    elif maker.get('canVisit'):
        visit_html = '<div class="visit-badge">Shop / Forge Visitable</div>'

    site_btn = ''
    if maker.get('url'):
        url = maker['url']
        RETAILER_DOMAINS = ['knifewear.com', 'japanesechefsknife.com', 'seisukeknife.com',
                            'cutleryandmore.com', 'chefknivestogo.com', 'tokushuknife.com']
        if any(d in url for d in RETAILER_DOMAINS):
            btn_label = 'Browse Knives &#8599;'
        else:
            btn_label = 'Visit Official Site &#8599;'
        site_btn = f'<a class="btn-primary" href="{url}" target="_blank" rel="noopener">{btn_label}</a>'

    related_cards = ''
    for r in related:
        rslug = r.get('slug') or slugify(r['nameEn'])
        rstars = stars_html(r['rating'])
        related_cards += f'''
        <a class="related-card" href="{rslug}.html">
          <div class="related-name">{r['nameEn']}</div>
          <div class="related-forge">{r['forge']}</div>
          <div class="related-stars">{rstars}</div>
          <div class="related-price">${r['priceMin']}&#8211;${r['priceMax']}</div>
        </a>'''

    maker_type = 'Blacksmith' if maker['type'] == 'individual' else 'Brand'
    title_seo = f"{maker['nameEn']} | {maker['region']} Japanese Knife {'Blacksmith' if maker['type']=='individual' else 'Maker'} | Japan Knife Makers Database"
    meta_desc = f"{maker['description'][:150]} Region: {maker['region']}, {maker['prefecture']}. Price: ${maker['priceMin']}&#8211;${maker['priceMax']}."

    rich_content = generate_rich_content(maker)

    # Biography セクション
    bio_text = BIOGRAPHY.get(maker['nameEn'], '')
    if bio_text:
        bio_paras = ''.join(
            f'<p class="description-text">{p.strip()}</p>'
            for p in bio_text.split('\n\n') if p.strip()
        )
        biography_section = f'<div class="section"><h2>Biography</h2>{bio_paras}</div>'
    else:
        biography_section = ''

    # Signature Knives セクション
    sig_knives = SIGNATURE_KNIVES.get(maker['nameEn'], [])
    if sig_knives:
        knife_items_html = ''.join(
            f'<div class="knife-item"><strong>{k["name"]}</strong><p>{k["desc"]}</p></div>'
            for k in sig_knives
        )
        signature_section = f'<div class="section"><h2>Signature Knife Series</h2><div class="knife-guide">{knife_items_html}</div></div>'
    else:
        signature_section = ''

    # Where to Buy セクション
    retailers = RETAILER_LINKS.get(maker['nameEn'], [])
    if retailers:
        retailer_cards_html = ''.join(
            f'<a class="retailer-link" href="{r["url"]}" target="_blank" rel="noopener"><div class="retailer-name">{r["name"]}</div><div class="retailer-note">{r["note"]} &#8599;</div></a>'
            for r in retailers
        )
        retailer_section = f'<div class="section"><h2>Where to Buy</h2><div class="retailer-grid">{retailer_cards_html}</div></div>'
    else:
        retailer_section = ''

    # 鋼材ガイド：一般説明は載せず、関連ブログへのリンクのみ
    steel_links_html = steel_guide_links(maker['steelTypes'])

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width,initial-scale=1.0"/>
  <!-- Google Analytics -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-KP6TF8CM7B"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', 'G-KP6TF8CM7B');
  </script>
  <title>{title_seo}</title>
  <meta name="description" content="{meta_desc}"/>
  <link rel="canonical" href="https://japan-knife-makers.com/items/{slug}.html"/>
  <meta property="og:title" content="{maker['nameEn']} &#8212; Japan Knife Makers Database"/>
  <meta property="og:description" content="{maker['description']}"/>
  <style>
    *,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
    :root{{--bg:#F7F5F0;--surface:#FFF;--navy:#1C2340;--gold:#B8933F;--gold-lt:#F0E6CC;--red:#8C2020;--text:#2A2A2A;--muted:#6B6B6B;--border:#E0DDD6;--radius:8px}}
    body{{font-family:'Georgia','Times New Roman',serif;background:var(--bg);color:var(--text);line-height:1.6}}
    a{{color:var(--navy);text-decoration:none}}
    a:hover{{text-decoration:underline}}
    nav{{background:var(--navy);padding:14px 24px;display:flex;align-items:center;gap:8px;font-family:'Helvetica Neue',Arial,sans-serif;font-size:.82rem}}
    nav a{{color:#8A90A8}}
    nav a:hover{{color:#fff;text-decoration:none}}
    nav .sep{{color:#3A4060}}
    .hero{{background:var(--navy);color:#fff;padding:40px 24px 36px;text-align:center}}
    .hero .kamon{{font-size:2.2rem;color:var(--gold);margin-bottom:8px}}
    .hero h1{{font-size:clamp(1.8rem,4vw,2.8rem);font-weight:normal;letter-spacing:.03em}}
    .hero .name-ja{{margin-top:6px;color:#8A90A8;font-family:'Helvetica Neue',Arial,sans-serif;font-size:.9rem}}
    .hero .badges{{margin-top:16px;display:flex;justify-content:center;gap:8px;flex-wrap:wrap}}
    .badge{{padding:4px 14px;border-radius:20px;font-family:'Helvetica Neue',Arial,sans-serif;font-size:.78rem;font-weight:600}}
    .badge-region{{background:var(--gold-lt);color:#7A5C20}}
    .badge-type{{background:#1E3060;color:#8AAAE8}}
    .badge-est{{background:#2A1A1A;color:#D08080}}
    .hero .stars{{margin-top:14px;display:flex;justify-content:center;gap:3px}}
    .star{{color:var(--gold);font-size:1.1rem}}
    .star.empty{{color:#3A4060}}
    .main{{max-width:860px;margin:0 auto;padding:32px 24px 64px}}
    .specs{{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px;margin-bottom:28px}}
    .spec-item{{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:14px 16px}}
    .spec-label{{display:block;font-family:'Helvetica Neue',Arial,sans-serif;font-size:.7rem;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin-bottom:4px}}
    .spec-val{{font-family:'Helvetica Neue',Arial,sans-serif;font-size:.95rem;font-weight:600;color:var(--navy)}}
    .section{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:24px;margin-bottom:20px}}
    .section h2{{font-size:1rem;font-family:'Helvetica Neue',Arial,sans-serif;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin-bottom:14px;padding-bottom:10px;border-bottom:1px solid var(--border)}}
    .description-text{{font-size:.95rem;line-height:1.75;color:var(--text);margin-bottom:12px}}
    .description-text:last-child{{margin-bottom:0}}
    .pill-list{{display:flex;flex-wrap:wrap;gap:6px}}
    .pill{{padding:4px 12px;background:var(--bg);border:1px solid var(--border);border-radius:20px;font-family:'Helvetica Neue',Arial,sans-serif;font-size:.8rem;color:var(--text)}}
    .pill.steel{{background:#F0F5F0;border-color:#C0D4C0;color:#2A4A2A}}
    .tag-list{{display:flex;flex-wrap:wrap;gap:6px}}
    .tag{{padding:3px 10px;border-radius:4px;font-size:.73rem;font-family:'Helvetica Neue',Arial,sans-serif;background:#F2F0EB;color:#5A5550;border:1px solid #E0DDD6}}
    .visit-badge{{display:inline-block;padding:6px 14px;border-radius:var(--radius);font-family:'Helvetica Neue',Arial,sans-serif;font-size:.82rem;color:#2A7A4A;background:#E8F5EE;border:1px solid #B8DFC8;margin-bottom:16px}}
    .visit-badge.exp{{color:#7A4A2A;background:#F5EEE8;border-color:#DFC8B8}}
    .region-box{{background:#F0F5FF;border:1px solid #C0D0E8;border-radius:var(--radius);padding:16px 20px;font-family:'Helvetica Neue',Arial,sans-serif;font-size:.85rem;line-height:1.7;color:#2A3A5A}}
    .steel-guide-item{{margin-bottom:16px;padding-bottom:16px;border-bottom:1px solid var(--border)}}
    .steel-guide-item:last-child{{margin-bottom:0;padding-bottom:0;border-bottom:none}}
    .steel-guide-item strong{{font-family:'Helvetica Neue',Arial,sans-serif;font-size:.9rem;color:var(--navy);display:block;margin-bottom:4px}}
    .steel-guide-item p{{font-size:.88rem;line-height:1.6;color:var(--muted)}}
    .knife-item{{margin-bottom:16px;padding-bottom:16px;border-bottom:1px solid var(--border)}}
    .knife-item:last-child{{margin-bottom:0;padding-bottom:0;border-bottom:none}}
    .knife-item strong{{font-family:'Helvetica Neue',Arial,sans-serif;font-size:.9rem;color:var(--navy);display:block;margin-bottom:4px}}
    .knife-item p{{font-size:.88rem;line-height:1.6;color:var(--muted)}}
    .retailer-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px}}
    .retailer-link{{display:block;padding:14px 16px;background:var(--bg);border:1px solid var(--border);border-radius:var(--radius);transition:border-color .2s,box-shadow .2s;text-decoration:none}}
    .retailer-link:hover{{border-color:var(--gold);box-shadow:0 2px 8px rgba(0,0,0,.08);text-decoration:none}}
    .retailer-name{{font-family:'Helvetica Neue',Arial,sans-serif;font-size:.88rem;font-weight:700;color:var(--navy);margin-bottom:4px}}
    .retailer-note{{font-family:'Helvetica Neue',Arial,sans-serif;font-size:.75rem;color:var(--muted)}}
    .btn-primary{{display:inline-block;padding:12px 28px;background:var(--navy);color:#fff;border-radius:var(--radius);font-family:'Helvetica Neue',Arial,sans-serif;font-size:.9rem;transition:background .2s}}
    .btn-primary:hover{{background:var(--gold);text-decoration:none;color:#fff}}
    .btn-back{{display:inline-block;padding:8px 18px;border:1.5px solid var(--border);border-radius:var(--radius);font-family:'Helvetica Neue',Arial,sans-serif;font-size:.82rem;color:var(--muted);transition:all .2s}}
    .btn-back:hover{{border-color:var(--navy);color:var(--navy);text-decoration:none}}
    .actions{{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin-top:4px}}
    .related-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:12px}}
    .related-card{{background:var(--bg);border:1px solid var(--border);border-radius:var(--radius);padding:14px;display:block;transition:transform .2s,box-shadow .2s}}
    .related-card:hover{{transform:translateY(-2px);box-shadow:0 4px 16px rgba(0,0,0,.1);text-decoration:none}}
    .related-name{{font-weight:bold;font-size:.88rem;color:var(--navy);margin-bottom:2px}}
    .related-forge{{font-size:.75rem;color:var(--muted);font-family:'Helvetica Neue',Arial,sans-serif;margin-bottom:4px}}
    .related-stars{{font-size:.75rem;color:var(--gold);margin-bottom:2px}}
    .related-price{{font-size:.75rem;color:var(--muted);font-family:'Helvetica Neue',Arial,sans-serif}}
    footer{{background:var(--navy);color:#8A90A8;text-align:center;padding:28px 24px;font-family:'Helvetica Neue',Arial,sans-serif;font-size:.8rem}}
    footer strong{{color:#fff}}
    @media(max-width:600px){{
      .hero{{padding:28px 16px 24px}}
      .main{{padding:20px 16px 48px}}
      .specs{{grid-template-columns:1fr 1fr}}
    }}
  </style>
</head>
<body>

<nav>
  <a href="../index.html">Japan Knife Makers</a>
  <span class="sep">&#8250;</span>
  <a href="../index.html?region={maker['region']}">{maker['region']}</a>
  <span class="sep">&#8250;</span>
  <span style="color:#fff">{maker['nameEn']}</span>
</nav>

<div class="hero">
  <div class="kamon">&#9876;</div>
  <h1>{maker['nameEn']}</h1>
  <div class="name-ja">{maker['nameJa']} &middot; {maker['forge']}</div>
  <div class="badges">
    <span class="badge badge-region">{maker['region']} &middot; {maker['prefecture']}</span>
    <span class="badge badge-type">{maker_type}</span>
    {f'<span class="badge badge-est">Est. {maker["foundedYear"]}</span>' if maker.get('foundedYear') else ''}
  </div>
  <div class="stars">{stars}</div>
</div>

<div class="main">

  <div class="specs">
    <div class="spec-item">
      <span class="spec-label">Region</span>
      <span class="spec-val">{maker['region']}, {maker['prefecture']}</span>
    </div>
    <div class="spec-item">
      <span class="spec-label">Handle Style</span>
      <span class="spec-val">{maker['handleStyle']}</span>
    </div>
    <div class="spec-item">
      <span class="spec-label">Price Range</span>
      <span class="spec-val">${maker['priceMin']}&#8211;${maker['priceMax']}</span>
    </div>
    <div class="spec-item">
      <span class="spec-label">Tier</span>
      <span class="spec-val">{price_label}</span>
    </div>
    {founded_html}
    <div class="spec-item">
      <span class="spec-label">Type</span>
      <span class="spec-val">{maker_type}</span>
    </div>
  </div>

  <div class="section">
    <h2>About {maker['nameEn']}</h2>
    {visit_html}
    {rich_content}
  </div>

  {biography_section}

  <div class="section">
    <h2>Specialty Knife Types</h2>
    <div class="pill-list">{specialty_pills}</div>
  </div>

  {signature_section}

  <div class="section">
    <h2>Steel Types Used</h2>
    <div class="pill-list">{steel_pills}</div>
    {steel_links_html}
  </div>

  <div class="section">
    <h2>Tags</h2>
    <div class="tag-list">{tag_spans}</div>
  </div>

  <div class="section">
    <h2>{'About These Makers' if maker['region'] == 'Multi-region' else 'About the ' + maker['region'] + ' Region'}</h2>
    <div class="region-box">{region_desc}</div>
  </div>

  {retailer_section}

  <div class="actions" style="margin-bottom:32px">
    {site_btn}
    <a class="btn-back" href="../index.html">&#8592; Back to All Makers</a>
  </div>

  {'<div class="section"><h2>' + ('Other Multi-region Brands' if maker["region"] == 'Multi-region' else 'Other ' + maker["region"] + ' Makers') + '</h2><div class="related-grid">' + related_cards + '</div></div>' if related_cards else ''}

</div>

<footer>
  <strong>Japan Knife Makers Database</strong>
  <p>An independent guide to Japanese knife-making traditions. &middot; <a href="../index.html" style="color:#8A90A8">&#8592; All Makers</a></p>
  <p style="margin-top:8px"><a href="../about.html" style="color:#8A90A8">About</a> &middot; <a href="../contact.html" style="color:#8A90A8">Contact</a> &middot; <a href="../privacy.html" style="color:#8A90A8">Privacy Policy</a></p>
</footer>

</body>
</html>'''

# ── トップページ用の静的カード（JavaScriptなしでも一覧が読めるように） ──
# index.html の JS render() と同じマークアップを出力する。JSが動く環境では
# data.json から再描画され、検索・絞り込みが従来どおり機能する。
INDEX_PRICE_LABEL = {'budget': 'under $100', 'mid': '$100–$300',
                     'high': '$300–$600', 'premium': '$600+'}
INDEX_EXCLUDED_TAGS = {'sakai', 'echizen', 'seki', 'tosa', 'sanjo', 'tsubame-sanjo',
                       'hirosaki', 'aomori', 'osaka', 'hyogo', 'miki', 'tokyo',
                       'multi-region', 'gyuto', 'yanagiba', 'deba', 'santoku', 'nakiri'}

def _esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def build_index_cards(makers):
    cards = []
    for m in makers:
        slug = m.get('slug') or slugify(m['nameEn'])
        stars = ''.join(
            f'<span class="star{"" if i < m["rating"] else " empty"}">★</span>'
            for i in range(5))
        spec = ''.join(f'<span class="pill">{_esc(s)}</span>' for s in m['specialtyTypes'][:4])
        steel = ''.join(f'<span class="pill steel">{_esc(s)}</span>' for s in m['steelTypes'][:3])
        price_label = INDEX_PRICE_LABEL.get(m['priceRange'], '')
        tlist = [t for t in m.get('tags', []) if t not in INDEX_EXCLUDED_TAGS][:4]
        toptags = ''.join(f'<span class="tag">{_esc(t.replace("-", " "))}</span>' for t in tlist)
        if m.get('workshopExperience'):
            visit = '<span class="visit-badge">\U0001f528 Workshop Experience</span>'
        elif m.get('canVisit'):
            visit = '<span class="visit-badge">\U0001f4cd Visitable</span>'
        else:
            visit = ''
        type_badge = 'Blacksmith' if m['type'] == 'individual' else 'Brand'
        est = (f'<span class="type-badge" style="background:#FFF0F0;color:#8C2020">Est. {m["foundedYear"]}</span>'
               if m.get('foundedYear') else '')
        tags_block = f'<div class="card-tags">{toptags}</div>' if toptags else ''
        cards.append(f'''    <div class="card" data-id="{m['id']}">
      <div class="card-header">
        <div class="card-title">
          <h2>{_esc(m['nameEn'])}</h2>
          <div class="name-ja">{_esc(m['nameJa'])} · {_esc(m['forge'])}</div>
        </div>
        <div class="rating">{stars}</div>
      </div>
      <div>
        <span class="region-badge">{_esc(m['region'])} · {_esc(m['prefecture'])}</span>
        <span class="type-badge">{type_badge}</span>
        {est}
      </div>
      <div class="card-meta">
        <div class="meta-row">
          <span class="meta-label">Specialty</span>
          <div class="pill-list">{spec}</div>
        </div>
        <div class="meta-row">
          <span class="meta-label">Steel</span>
          <div class="pill-list">{steel}</div>
        </div>
        <div class="meta-row">
          <span class="meta-label">Handle</span>
          <span class="meta-val">{_esc(m['handleStyle'])}</span>
        </div>
        <div class="meta-row">
          <span class="meta-label">Price</span>
          <span class="price-range"><strong>{price_label}</strong> (${m['priceMin']}–${m['priceMax']})</span>
        </div>
      </div>
      <p class="description">{_esc(m['description'])}</p>
      {tags_block}
      <div class="card-footer">
        <div>{visit}</div>
        <a class="btn-detail" href="items/{slug}.html">View Details →</a>
      </div>
    </div>''')
    return '\n'.join(cards)

def write_index_cards(makers, path='index.html'):
    with open(path, encoding='utf-8') as f:
        html = f.read()
    start, end = '<!-- CARDS:START', '<!-- CARDS:END'
    i = html.index(start); i = html.index('-->', i) + 3
    j = html.index(end)
    cards = '\n' + build_index_cards(makers) + '\n    '
    html = html[:i] + cards + html[j:]
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"OK: {path} (static cards injected)")

# ── メイン処理 ──
def main():
    with open('data.json', encoding='utf-8') as f:
        makers = json.load(f)

    os.makedirs('items', exist_ok=True)
    slug_map = {}

    for maker in makers:
        slug = maker.get('slug') or slugify(maker['nameEn'])
        slug_map[maker['id']] = slug
        if maker.get('customPage'):  # 手作りのページは上書きしない
            print(f"SKIP (custom page): {slug}")
            continue
        html = build_page(maker, makers, slug)
        path = os.path.join('items', f'{slug}.html')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(html)
        print(f"OK: {path}")

    write_index_cards(makers)

    print(f"\nDone: {len(makers)} HTML files generated in items/")
    print("\n--- slug map ---")
    for mid, slug in slug_map.items():
        print(f"  {mid}: '{slug}'")

if __name__ == '__main__':
    main()
