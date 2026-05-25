"""
Romanization mapping for Tokyo municipalities.
This module is imported by other scripts to ensure consistent romanization.
"""

# 23 special wards (-ku) + Tama area cities (-shi) + Western Tokyo towns/villages
MUNICIPALITY_ROMAJI = {
    # 23 special wards
    "千代田区":   "Chiyoda-ku",
    "中央区":     "Chuo-ku",
    "港区":       "Minato-ku",
    "新宿区":     "Shinjuku-ku",
    "文京区":     "Bunkyo-ku",
    "台東区":     "Taito-ku",
    "墨田区":     "Sumida-ku",
    "江東区":     "Koto-ku",
    "品川区":     "Shinagawa-ku",
    "目黒区":     "Meguro-ku",
    "大田区":     "Ota-ku",
    "世田谷区":   "Setagaya-ku",
    "渋谷区":     "Shibuya-ku",
    "中野区":     "Nakano-ku",
    "杉並区":     "Suginami-ku",
    "豊島区":     "Toshima-ku",
    "北区":       "Kita-ku",
    "荒川区":     "Arakawa-ku",
    "板橋区":     "Itabashi-ku",
    "練馬区":     "Nerima-ku",
    "足立区":     "Adachi-ku",
    "葛飾区":     "Katsushika-ku",
    "江戸川区":   "Edogawa-ku",
    
    # Tama area cities
    "八王子市":   "Hachioji-shi",
    "立川市":     "Tachikawa-shi",
    "武蔵野市":   "Musashino-shi",
    "三鷹市":     "Mitaka-shi",
    "青梅市":     "Ome-shi",
    "府中市":     "Fuchu-shi",
    "昭島市":     "Akishima-shi",
    "調布市":     "Chofu-shi",
    "町田市":     "Machida-shi",
    "小金井市":   "Koganei-shi",
    "小平市":     "Kodaira-shi",
    "日野市":     "Hino-shi",
    "東村山市":   "Higashimurayama-shi",
    "国分寺市":   "Kokubunji-shi",
    "国立市":     "Kunitachi-shi",
    "福生市":     "Fussa-shi",
    "狛江市":     "Komae-shi",
    "東大和市":   "Higashiyamato-shi",
    "清瀬市":     "Kiyose-shi",
    "東久留米市": "Higashikurume-shi",
    "武蔵村山市": "Musashimurayama-shi",
    "多摩市":     "Tama-shi",
    "稲城市":     "Inagi-shi",
    "羽村市":     "Hamura-shi",
    "あきる野市": "Akiruno-shi",
    "西東京市":   "Nishitokyo-shi",
    
    # Towns and villages in Nishitama
    "西多摩郡瑞穂町":   "Mizuho-machi",
    "西多摩郡日の出町": "Hinode-machi",
    "西多摩郡奥多摩町": "Okutama-machi",
    "西多摩郡檜原村":   "Hinohara-mura",
    
    # Island municipalities (just in case)
    "大島町":     "Oshima-machi",
    "利島村":     "Toshima-mura",
    "新島村":     "Niijima-mura",
    "神津島村":   "Kozushima-mura",
    "三宅村":     "Miyake-mura",
    "御蔵島村":   "Mikurajima-mura",
    "八丈町":     "Hachijo-machi",
    "青ヶ島村":   "Aogashima-mura",
    "小笠原村":   "Ogasawara-mura",
}


# Selected Shinjuku-ku districts -> romaji.
# Used for chart labels when we want axis text that the grading audience can
# read. We only romanize the districts that appear in the analysis. For other
# districts we keep the Japanese text as-is (it will render correctly when a
# Japanese-capable matplotlib font is configured at the top of the notebook).
SHINJUKU_DISTRICT_ROMAJI = {
    "西新宿":         "Nishi-Shinjuku",
    "北新宿":         "Kita-Shinjuku",
    "新宿":           "Shinjuku",
    "西早稲田":       "Nishi-Waseda",
    "下落合":         "Shimo-Ochiai",
    "高田馬場":       "Takadanobaba",
    "中落合":         "Naka-Ochiai",
    "大久保":         "Okubo",
    "富久町":         "Tomihisa-cho",
    "西落合":         "Nishi-Ochiai",
    "百人町":         "Hyakunin-cho",
    "上落合":         "Kami-Ochiai",
    "四谷":           "Yotsuya",
    "原町":           "Hara-machi",
    "市谷薬王寺町":   "Ichigaya-Yakuoji-cho",
    "山吹町":         "Yamabuki-cho",
    "若松町":         "Wakamatsu-cho",
    "新小川町":       "Shin-Ogawa-machi",
    "余丁町":         "Yocho-machi",
    "大京町":         "Daikyo-cho",
    "早稲田鶴巻町":   "Waseda-Tsurumaki-cho",
    "弁天町":         "Benten-cho",
    "歌舞伎町":       "Kabukicho",
    "市谷本村町":     "Ichigaya-Honmura-cho",
    "西五軒町":       "Nishi-Gokencho",
    "南元町":         "Minami-Motomachi",
    "東五軒町":       "Higashi-Gokencho",
    "戸山":           "Toyama",
    "住吉町":         "Sumiyoshi-cho",
    "舟町":           "Funamachi",
    "市谷仲之町":     "Ichigaya-Nakanocho",
    "四谷三栄町":     "Yotsuya-Saneicho",
    "矢来町":         "Yarai-cho",
    "若葉":           "Wakaba",
    "四谷坂町":       "Yotsuya-Sakamachi",
    "荒木町":         "Araki-cho",
    "左門町":         "Samon-cho",
    "水道町":         "Suido-cho",
    "市谷柳町":       "Ichigaya-Yanagicho",
    "市谷砂土原町":   "Ichigaya-Sadoharacho",
    "中井":           "Nakai",
    "白銀町":         "Shirogane-cho",
    "内藤町":         "Naito-machi",
    "早稲田町":       "Waseda-machi",
    "神楽坂":         "Kagurazaka",
    "箪笥町":         "Tansu-machi",
    "北町":           "Kita-machi",
    "天神町":         "Tenjin-cho",
    "市谷加賀町":     "Ichigaya-Kagacho",
    "市谷田町":       "Ichigaya-Tamachi",
    "赤城下町":       "Akagishita-machi",
    "南町":           "Minami-machi",
    "筑土八幡町":     "Tsukudo-Hachiman-cho",
    "中里町":         "Nakazato-cho",
    "若宮町":         "Wakamiya-cho",
    "南山伏町":       "Minami-Yamabushi-cho",
    "下宮比町":       "Shimomiyabi-cho",
    "喜久井町":       "Kikui-cho",
    "払方町":         "Haraikata-machi",
    "二十騎町":       "Nijukki-machi",
    "市谷甲良町":     "Ichigaya-Korai-cho",
    "市谷台町":       "Ichigaya-Daimachi",
    "市谷本村町":     "Ichigaya-Honmura-cho",
    "市谷左内町":     "Ichigaya-Sanai-cho",
    "北山伏町":       "Kita-Yamabushi-cho",
    "改代町":         "Kaitai-cho",
    "納戸町":         "Nando-machi",
    "横寺町":         "Yokodera-machi",
    "愛住町":         "Aizumi-cho",
    "中町":           "Naka-machi",
    "袋町":           "Fukuro-machi",
    "築地町":         "Tsukiji-machi",
    "信濃町":         "Shinano-machi",
    "戸塚町":         "Totsuka-machi",
    "河田町":         "Kawada-cho",
    "早稲田南町":     "Waseda-Minami-cho",
    "南榎町":         "Minami-Enoki-cho",
    "東榎町":         "Higashi-Enoki-cho",
    "榎町":           "Enoki-cho",
    "須賀町":         "Suga-cho",
    "岩戸町":         "Iwato-cho",
    "四谷本塩町":     "Yotsuya-Honshio-cho",
    "落合":           "Ochiai",  # not a real district but a compound area name
}


def romanize_district(d):
    """Best-effort romanization of a district name. Returns the original
    Japanese if no mapping is known (a Japanese-capable font is needed
    to render it)."""
    if d is None:
        return d
    return SHINJUKU_DISTRICT_ROMAJI.get(d, d)


# Other value translations (data values from MLIT CSV)
PRICE_INFO_TYPE_EN = {
    "成約価格情報":     "closed_price",
    "不動産取引価格情報": "transaction_price",
}

# "改装" (renovation status)
RENOVATION_EN = {
    "未改装":     "not_renovated",
    "改装済み":   "renovated",
}

# "取引の事情等" (transaction circumstances)
TRANSACTION_CIRCUMSTANCES_EN = {
    "調停・競売等":     "auction_or_mediation",
    "関係者間取引":     "related_party",
    "その他事情有り":   "other_circumstances",
    "瑕疵有りの可能性": "possible_defect",
    "他の権利・負担付き": "encumbered",
}
