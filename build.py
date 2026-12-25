"""Rebuild Economic Nations with Python 3. Run from this directory."""

from pathlib import Path
import json

root = Path(__file__).resolve().parent
out = root / "jsons"
(out / "translations").mkdir(exist_ok=True, parents=True)


def save(key, x):
    (out / (key + ".json")).write_text(
        json.dumps(x, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


ko = {}


def tr(en, kr):
    assert ko.setdefault(en, kr) == kr, en
    return en


def pair(x):
    return tr(*x.split("|"))


def gt(k, n):
    return f"<when number of [{k}] is more than [{n}]>"


def lt(k, n):
    return f"<when number of [{k}] is less than [{n}]>"


def eq(k, n):
    return f"<when number of [{k}] is between [{n}] and [{n}]>"


def join(*xs):
    return " ".join(filter(None, xs))


def put(k, v, cond=""):
    return join(f"Set [{k}] to [{v}]", cond, "<hidden from users>")


def inc(k, v, limit=100, cond=""):
    return put(k, f"min({limit},max(0,[{k}]+({v})))", cond)


def bonus(k, v, c=""):
    return join(f"[{v:+}]% [{k}] [in all cities]", c)


def gain(n):
    return f"Gain [{n}] [Gold]"


def row(label, ops, gate=""):
    return dict(
        text=pair(label),
        uniques=[
            join(x, "<hidden from users>" if "<hidden from users>" not in x else "")
            for x in (["Only available " + gate] if gate else []) + ops
        ],
    )


nations = []
buildings = []
units = []
events = []
stock = []
rules = []


def resource(name, kr):
    stock.append(
        dict(
            name=tr(name, kr),
            resourceType="Strategic",
            uniques=[
                "Stockpiled",
                "Cannot be traded",
                "Not shown on world screen",
                "Will not be displayed in Civilopedia",
            ],
        )
    )
    return name


stage = resource("Charter Chapter", "경제사 단계")
score = resource("Charter Reach", "특화 산업 발전도")
wait = resource("Charter Interval", "다음 경제사까지 남은 최소 턴")
policy = resource("Charter Direction", "산업 노선")
share = resource("Investor Approval", "주주 만족도")
mandate = resource("Civil Mandate", "통치 정당성")
record = resource("Charter Settlement", "결산 횟수")
cool = resource("Charter Review", "감사 유예")
pending = resource("Charter Desk", "특화 보고서 대기")
pc = "Private Capital"
unrest = "Social Unrest"
trust = "Business Confidence"
heat = "Speculation"
# Name, leader, trait, city names, colours, bias, facility, technology, target, alternative, firm, score, explanation.
data = [
    (
        "Hudson's Bay Company|허드슨만 회사",
        "Prince Rupert|루퍼트 왕자",
        "Northern Fur Network|북방 모피 교역망",
        "York Factory|요크 팩토리;Moose Factory|무스 팩토리;Fort Albany|올버니 요새;Fort Churchill|처칠 요새;Fort Edmonton|에드먼턴 요새;Fort Vancouver|밴쿠버 요새;Fort Garry|개리 요새;Fort Langley|랭글리 요새",
        "173b37 fce7b5",
        "Tundra",
        "Fur Trading Post|모피 교역소",
        "Trapping",
        21,
        1,
        "Timber",
        "2*[Available Furs]+[Available Deer]+floor(([Worked [Tundra] Tiles]+[Worked [Snow] Tiles])/2)",
        "Furs count twice. Deer and every two worked tundra or snow tiles extend your network.|모피 2점, 사슴 1점, 일하는 툰드라와 설원 합계 2칸당 1점입니다.",
    ),
    (
        "British East India Company|영국 동인도 회사",
        "Robert Clive|로버트 클라이브",
        "Royal Trade Charter|왕실 독점 특허장",
        "Fort William|윌리엄 요새;Fort St George|세인트 조지 요새;Bombay Castle|봄베이 성;Surat|수라트;Patna|파트나;Bencoolen|벵쿨렌;Fort Marlborough|말버러 요새;Cossimbazar|카심바자르",
        "812439 ffe7bd",
        "Coast",
        "Chartered Factory|특허 상관",
        "Currency",
        6,
        12,
        "Trade",
        "[Available Cotton]+[Available Silk]+[Available Spices]+[Available Sugar]+[Foreign Partners]",
        "Cotton, silk, spices, sugar and open borders each add one point.|면화·비단·향신료·설탕·개방 국경 상대마다 1점입니다.",
    ),
    (
        "Dutch East India Company|네덜란드 동인도 회사",
        "Jan Pieterszoon Coen|얀 피터르스존 쿤",
        "Seventeen Directors|17인 이사회",
        "Batavia|바타비아;Ambon|암본;Banda Neira|반다네이라;Malacca|말라카;Galle|갈레;Fort Zeelandia|제일란디아 요새;Makassar|마카사르;Deshima|데지마",
        "192f58 ffb549",
        "Coast",
        "Spice Exchange|향신료 거래소",
        "Compass",
        22,
        23,
        "Trade",
        "2*[Available Spices]+[Foreign Partners]+[[Harbor] Buildings]+[Trade Firm Overseas]",
        "Spices count twice. Harbors, open borders and the trade branch add one each.|향신료 2점, 항구·개방 국경 상대·무역 기업 해외 지사마다 1점입니다.",
    ),
    (
        "Swiss Confederation|스위스 연방",
        "Alfred Escher|알프레트 에셔",
        "Alpine Custody|알프스의 금고",
        "Bern|베른;Basel|바젤;Lausanne|로잔;Lucerne|루체른;Lugano|루가노;Winterthur|빈터투어;St Gallen|장크트갈렌;Chur|쿠어",
        "be2534 fff7e5",
        "Hill",
        "Cantonal Bank|주립 은행",
        "Banking",
        8,
        15,
        "Finance",
        "(1-[Wartime])*(floor([Credit Score]/25)+[[Bank] Buildings]+[Foreign Partners])",
        "Peace grants one point per bank, partner and 25 credit. War suspends the entire bonus.|평시 은행·개방 국경 상대·신용 25당 1점입니다. 전쟁 중에는 발전도가 0이 됩니다.",
    ),
    (
        "Argentina|아르헨티나",
        "Domingo Sarmiento|도밍고 사르미엔토",
        "Granary of the Pampas|팜파스의 곡창",
        "Buenos Aires|부에노스아이레스;Cordoba del Plata|코르도바;Rosario|로사리오;Mendoza|멘도사;La Plata|라플라타;Salta|살타;Santa Fe|산타페;Tucuman|투쿠만",
        "70c8e6 122649",
        "Grassland",
        "Refrigerated Depot|냉장 물류창고",
        "Machinery",
        19,
        0,
        "Processed Food",
        "[Available Wheat]+[Available Cattle]+floor([Foodstuffs Surplus]/4)+[Processed Food Exports]",
        "Each wheat, cattle, processed food export and four surplus foodstuffs add one point.|밀·소·가공식품 수출 1개당, 식료품 잉여 4개당 1점입니다.",
    ),
    (
        "Saudi Arabia|사우디아라비아",
        "Abdulaziz|압둘아지즈",
        "Desert Concessions|사막의 개발권",
        "Riyadh|리야드;Jeddah|제다;Dammam|담맘;Dhahran|다란;Tabuk|타부크;Jubail|주바일;Abha|아브하;Yanbu|얀부",
        "07583e fff4c9",
        "Desert",
        "Sovereign Fund|국부펀드",
        "Biology",
        20,
        9,
        "Fuel",
        "2*[Available Oil]+floor([Fuel Output]/3)+[Fuel Exports]",
        "Oil adds two points. Three fuel output or one fuel export adds one.|석유 2점, 연료 생산 3개당 1점, 연료 수출 1개당 1점입니다.",
    ),
    (
        "Republic of Singapore|싱가포르 공화국",
        "Lee Kuan Yew|리콴유",
        "Free Port|자유항",
        "Singapore Harbour|싱가포르항;Jurong|주롱;Changi|창이;Woodlands|우드랜즈;Tampines|탬피니스;Punggol|풍골;Clementi|클레멘티;Serangoon|세랑군",
        "f1e4ce a5283b",
        "Coast",
        "Transshipment Terminal|환적 터미널",
        "Compass",
        16,
        17,
        "Trade",
        "[Foreign Partners]+min(3,[Import Value])+min(3,[Export Value])+max(0,3-[Cities])",
        "Open borders and import and export values up to three each add points. One or two cities earn a compactness bonus.|개방 국경 상대마다 1점, 수입액·수출액 각각 최대 3점, 도시 1~2개면 추가 2~1점입니다.",
    ),
    (
        "Hanseatic League|한자동맹",
        "Heinrich Sudermann|하인리히 주더만",
        "League of Ports|항구 도시 연합",
        "Lubeck|뤼베크;Visby|비스뷔;Rostock|로스토크;Wismar|비스마르;Stralsund|슈트랄준트;Danzig|단치히;Reval|레발;Kontor Bergen|베르겐 상관",
        "49355d ffdf93",
        "Coast",
        "Hanseatic Kontor|한자 상관",
        "Guilds",
        1,
        7,
        "Timber",
        "min([Cities],[[Market] Buildings])+[[Harbor] Buildings]+[Foreign Partners]",
        "Markets, harbors and open borders each add a point.|시장·항구·개방 국경 상대마다 1점입니다.",
    ),
]
stories = [
    (
        "Winter Pelts|겨울 모피 경매",
        "Merger on the Bay|북서 회사 합병 협상",
        "Beaver Stocks Decline|비버 개체 수 감소",
        "Department Stores|백화점 사업 진출",
    ),
    (
        "Customs at the Fort|상관의 관세권",
        "The Revenue Grant|현지 조세권 획득",
        "Sepoy Mutiny|세포이 항쟁",
        "Crown or Company|왕실 직할과 회사 자치",
    ),
    (
        "First Subscription|최초 주식 공모",
        "Spice Auction|향신료 경매",
        "Unpaid Dividends|배당금 지급 위기",
        "Oceanic Credit|해양 신용망",
    ),
    (
        "Cantonal Deposits|주 정부 예금",
        "Alpine Clearing House|알프스 청산소",
        "Alpine Capital Flight|예금 이탈",
        "Medical Finance|의료 산업 금융",
    ),
    (
        "Ranching Frontier|목축 지대 개척",
        "Cold Chain|냉장 수송망",
        "Grain Glut|곡물 공급 과잉",
        "Export Diversification|수출 다각화",
    ),
    (
        "Oasis Survey|오아시스 지질 조사",
        "Oil Concessions|석유 개발권",
        "Oil Price Shock|유가 충격",
        "Beyond Oil|탈석유 투자",
    ),
    (
        "Strait Pilotage|해협 도선 사업",
        "Container Hub|컨테이너 허브",
        "Interrupted Shipping|운송망 단절",
        "Silicon Port|반도체 항구",
    ),
    (
        "First Diet of Towns|첫 도시 대표 회의",
        "Baltic Convoy|발트해 호송대",
        "Port Defections|항구 도시 이탈",
        "Federal Charter|연합 헌장",
    ),
]
goods = {
    0: "Foodstuffs|식료품",
    1: "Timber|목재",
    6: "Clothing|의류",
    7: "Furniture|가구",
    8: "Paper Goods|종이",
    9: "Industrial Chemicals|산업 화학품",
    12: "Ammunition|탄약",
    15: "Medical Supplies|의료품",
    16: "Consumer Electronics|가전제품",
    17: "Computing Equipment|컴퓨터",
    19: "Processed Food|가공식품",
    20: "Fuel|연료",
    21: "Luxury Clothes|고급 의류",
    22: "Pleasure Goods|기호품",
    23: "Luxury Goods|사치품",
}
for val in goods.values():
    pair(val)


def event(key, body, rows):
    events.append(
        dict(name=pair(key), text=pair(body), presentation="Alert", choices=rows)
    )


def silent(key, ops):
    events.append(
        dict(
            name=key, presentation="None", choices=[row("Post accounts|장부 결산", ops)]
        )
    )


def call(key, guard=""):
    return join(f"Triggers a [{key}] event", guard, "<hidden from users>")


def add(k, n):
    return inc(k, n, 999 if k == pc else 100)


def hue(code):
    return list(bytes.fromhex(code))


silent("Open Charter Desk", [put(pending, 1)])


def tier(k, n, interval=1):
    result = []
    for v in range(0, n + 1, interval):
        a = str(v) if interval == 1 or v == n else f"{v}–{v+interval-1}"
        result.append(
            row(
                f"{k} · {a}|{ko[k]} · {a}",
                [put(pending, 0)],
                f"<when number of [{k}] is between [{v}] and [{min(n,v+interval-1)}]>",
            )
        )
    return result


unitspec = [
    (
        "Bay Trapper|모피 사냥꾼",
        "Scout",
        "Scout",
        3,
        5,
        30,
        "Agriculture",
        "Scientific Theory",
        None,
    ),
    (
        "Company Sepoy|회사 세포이",
        "Musketman",
        "Gunpowder",
        2,
        24,
        125,
        "Gunpowder",
        "Rifling",
        "Rifleman",
    ),
    (
        "East Indiaman|동인도 무역선",
        "Caravel",
        "Melee Water",
        5,
        22,
        120,
        "Astronomy",
        "Combustion",
        "Ironclad",
    ),
]
companyrules = [
    bonus("Gold", 6, gt(share, 74)),
    bonus("Gold", -8, lt(share, 25)),
    bonus("Culture", 6, gt(mandate, 74)),
    bonus("Production", -8, lt(mandate, 25)),
]
for i, (
    name,
    leader,
    trait,
    towns,
    color,
    bias,
    facility,
    tech,
    main,
    alt,
    firm,
    expr,
    intro,
) in enumerate(data):
    name, leader, trait, facility, intro = map(
        pair, [name, leader, trait, facility, intro]
    )
    company = i < 3
    a, z = [hue(v) for v in color.split()]
    focus, other = [goods[x].split("|")[0] for x in [main, alt]]
    desc = tr(
        f"{intro} Build {facility} for two points each. At three and six points earn one additional private capital per turn. At five points your {firm} company earns two equity per turn.",
        f"{ko[intro]} {ko[facility]}마다 2점입니다. 3점과 6점에 각각 턴당 민간 자본 +1, 5점부터 해당 기업에 턴당 자기자본 +2입니다.",
    )
    special = [
        [
            "[+1 Gold] from [Tundra] tiles [in all cities]",
            "[+1 Gold] from [Snow] tiles [in all cities]",
            "[+1 Production] from [Furs] tiles [in all cities]",
            bonus("Production", -4),
        ],
        [
            "[+2 Gold] from [Cotton] tiles [in all cities]",
            "[+1 Gold] from [Spices] tiles [in all cities]",
            bonus("Production", 8, gt("Wartime", 0)),
            bonus("Culture", -5),
        ],
        [
            "[+2 Gold] from [Spices] tiles [in all cities]",
            bonus("Gold", 8, gt("Foreign Partners", 0)),
            bonus("Gold", -12, gt(heat, 69)),
        ],
        [
            bonus("Gold", 8, eq("Wartime", 0)),
            bonus("Gold", -15, gt("Wartime", 0)),
            "[+1 Science] from [Hill] tiles [in all cities]",
        ],
        [
            "[+1 Food, +1 Gold] from [Wheat] tiles [in all cities]",
            "[+1 Production, +1 Gold] from [Cattle] tiles [in all cities]",
            bonus("Gold", -6, lt("Foodstuffs Price", 60)),
        ],
        [
            "[+1 Gold] from [Desert] tiles [in all cities]",
            "[+3 Gold, +2 Production] from [Oil] tiles [in all cities]",
            bonus("Gold", -10, join(gt("Fuel Output", 0), lt("Fuel Price", 70))),
        ],
        [
            "[+1 Gold] from [Coast] tiles [in all cities]",
            bonus("Science", 10, lt("Cities", 4)),
            bonus("Gold", -10, gt("External Shock", 0)),
        ],
        [
            "[+1 Production] from every [Market]",
            "[+2 Gold] from every [Harbor]",
            bonus("Gold", 6, gt("Foreign Partners", 1)),
            bonus("Gold", -6, gt("Overload", 0)),
        ],
    ][i]
    nations.append(
        dict(
            name=name,
            leaderName=leader,
            adjective=[name],
            startBias=[bias],
            preferredVictoryType="Economic",
            uniqueName=trait,
            outerColor=a,
            innerColor=z,
            cities=[pair(t) for t in towns.split(";")],
            spyNames=[
                pair(t)
                for t in [
                    "Amber Courier|호박색 전령",
                    "Blue Finch|파랑새",
                    "Ivory Seal|상아 인장",
                    "Night Watch|야경꾼",
                    "Courier Seven|제7전령",
                    "Brass Compass|황동 나침반",
                    "Scarlet Sail|붉은 돛",
                    "Silver Key|은빛 열쇠",
                ]
            ],
            uniques=special
            + [bonus("Production", 5, gt(score, 7))]
            + (companyrules if company else [])
            + ["Comment [" + desc + "]"],
            startIntroPart1=desc,
            startIntroPart2=tr(
                f"Will you specialize in {focus} or develop {other}? Your capital offers a free industry report.",
                f"{ko[focus]} 특화와 {ko[other]} 육성 중 어느 길을 택하시겠습니까? 수도에서 산업 보고서를 0금에 구입하세요.",
            ),
            introduction=tr(
                f"Welcome to {name}. Let us establish a lasting exchange.",
                f"{ko[name]}에 오신 것을 환영합니다. 오래 이어질 교역을 시작합시다.",
            ),
            declaringWar=pair(
                "Our negotiations have failed. Prepare your defenses.|협상이 결렬됐습니다. 방어를 준비하십시오."
            ),
            attacked=pair(
                "You shall pay dearly for this breach of trust.|신의를 저버린 대가를 치르게 될 것입니다."
            ),
            defeated=pair(
                "Our books are closed. Protect our people.|마지막 장부를 덮습니다. 우리 국민을 지켜 주십시오."
            ),
            neutralHello=pair("What news from the markets?|시장 소식은 어떻습니까?"),
            hateHello=pair("State your terms quickly.|용건만 말씀하십시오."),
            tradeRequest=pair(
                "Would these terms suit both sides?|이 조건이라면 양측 모두 만족할 수 있겠습니까?"
            ),
        )
    )
    if company:
        unit, replaces, typ, mv, strength, cost, req, obs, upgrade = unitspec[i]
        u = dict(
            name=pair(unit),
            uniqueTo=name,
            replaces=replaces,
            unitType=typ,
            movement=mv,
            strength=strength,
            cost=cost,
            requiredTech=req,
            obsoleteTech=obs,
            uniques=[
                ["Never appears as a Barbarian unit", "[+1] Sight"],
                [],
                ["[+1] Sight", "Withdraws before melee combat <with [80]% chance>"],
            ][i],
        )
        if upgrade:
            u["upgradesTo"] = upgrade
        if not i:
            u["promotions"] = ["Ignore terrain cost"]
        units.append(u)
    buildings.append(
        dict(
            name=facility,
            uniqueTo=name,
            requiredTech=tech,
            cost=[55, 85, 115, 130, 120, 170, 110, 100][i],
            maintenance=1,
            gold=2,
            **{
                [
                    "production",
                    "culture",
                    "science",
                    "science",
                    "food",
                    "production",
                    "science",
                    "production",
                ][i]: [1, 1, 1, 2, 2, 2, 2, 1][i]
            },
            uniques=[
                "Comment ["
                + pair(
                    "Adds two points to the national industry score.|특화 산업 발전도 2점을 제공합니다."
                )
                + "]"
            ],
        )
    )
    report = name + " Industry Report"
    title = report + "|" + ko[name] + " 산업 보고서"
    report = pair(title)
    buildings.append(
        dict(
            name=report,
            uniqueTo=name,
            cost=0,
            uniques=[
                "Unbuildable",
                "Can be purchased for [0] [Gold] [in capital]",
                "Only available <for [Human player] Civilizations> "
                + lt(pending, 1)
                + " <hidden from users>",
                call("Open Charter Desk"),
                call("Review " + report),
                f"Remove [{report}] [in this city] <hidden from users>",
                "Comment ["
                + pair(
                    "Purchase and return to the map to see your industry and charter.|구매 후 세계 화면으로 돌아가면 특화 산업과 경제사를 확인합니다."
                )
                + "]",
            ],
        )
    )
    rows = tier(score, 10) + tier(stage, 4) + tier(wait, 12)
    if company:
        rows += tier(share, 100, 10) + tier(mandate, 100, 10)
    for idx, prod in enumerate([focus, other], 1):
        rows.append(
            row(
                f"Active sector · {prod}|특화 업종 · {ko[prod]}",
                [put(pending, 0)],
                eq(policy, idx),
            )
        )
    rows.append(row("Close industry report|산업 보고서 닫기", [put(pending, 0)]))
    notes = [
        "Furs generate another private capital each turn.|모피 보유 시 턴당 민간 자본 +1.",
        "From five points remit two gold per turn for one supply reserve.|5점부터 턴당 2금을 본국에 송금하고 보급 비축 +1.",
        "From five points speculation rises by one. A listed trade firm earns two private capital.|5점부터 투기 +1, 무역 기업 상장 시 민간 자본 +2.",
        "At peace with four points confidence rises by one. War costs two confidence each turn.|평시 4점부터 신뢰 +1, 전시 신뢰 −2.",
        "A foodstuffs price of 120 or more attracts two private capital.|식료품 시세 120 이상이면 민간 자본 +2.",
        "Net fuel exports attract two private capital per turn.|연료 순수출 시 턴당 민간 자본 +2.",
        "Positive import value earns one political power per turn.|수입 평가액이 양수이면 턴당 정치력 +1.",
        "Two or more harbors earn one private capital per turn.|항구 2개 이상이면 턴당 민간 자본 +1.",
    ][i].split("|")
    event(
        "Review " + title, desc + " " + notes[0] + "|" + ko[desc] + " " + notes[1], rows
    )
    civ = f"<for [{name}] Civilizations>"
    namekey = "Settle " + name
    ops = [put(pending, 0), inc(wait, -1), inc(cool, -1)]
    if company:
        ops += [put(k, 55, eq(record, 0)) for k in [share, mandate]]
    pts = f"min(10,({expr})+2*[[{facility}] Buildings])"
    if i == 3:
        pts = f"(1-[Wartime])*{pts}"
    ops += [
        put(score, pts),
        put("National Identity", 35 + i),
        inc(record, 1, 9999),
        inc(pc, f"min(2,floor([{score}]/3))", 999),
        inc(
            firm + " Firm Funds",
            2,
            9999,
            join(gt(score, 4), gt(firm + " Firm Owner", 0)),
        ),
    ]
    if company:
        ops += [
            put(
                share,
                f"min(100,max(0,[Investor Approval]+min(1,[{firm} Firm Operating])+min(1,max(0,[{score}]-4))-1-min(1,[Depression Turns])))",
            ),
            put(
                mandate,
                "min(100,max(0,[Civil Mandate]+min(1,max(0,[Standard of Living]-59))-min(1,max(0,45-[Standard of Living]))-min(1,[Dominant Firms])))",
            ),
        ]
    ops += [
        [inc(pc, 1, 999, gt("Available Furs", 0))],
        [
            "Gain [-2] [Gold] " + gt(score, 4),
            inc("Supply Reserve", 1, 100, gt(score, 4)),
        ],
        [inc(heat, 1, 100, gt(score, 4)), inc(pc, 2, 999, gt("Trade Firm Listed", 0))],
        [
            inc(trust, 1, 100, join(eq("Wartime", 0), gt(score, 3))),
            inc(trust, -2, 100, gt("Wartime", 0)),
        ],
        [inc(pc, 2, 999, gt("Foodstuffs Price", 119))],
        [inc(pc, 2, 999, gt("Fuel Exports", 0))],
        [inc("Political Power", 1, 120, gt("Import Value", 0))],
        [inc(pc, 1, 999, gt("[Harbor] Buildings", 1))],
    ][i]
    silent(namekey, ops)
    rules.append(call(namekey, join("<upon turn start>", civ, gt("Cities", 0))))
    # A single dispatch is evaluated after market and legislature eligibility.
    routes = []

    def route(key, body, rows, condition):
        event(key, body, rows)
        routes.append(
            row("Post accounts|장부 결산", [call(key.split("|")[0])], condition)
        )

    def step(n):
        return [put(stage, n), put(wait, 12), put("Investor Cooldown", 4)]

    def sector(j):
        return [put("National Sector", [main, alt][j - 1] + 1), put(policy, j)]

    if company:
        route(
            "Charter audit · " + name + "|" + ko[name] + " 경영 감사",
            "A low rating has triggered a review. Boost one side or accept a six-turn freeze.|지표가 25 미만입니다. 한쪽을 지원하거나 6턴간 긴축을 감수하세요.",
            [
                row(
                    "Pay dividends · 40 gold, approval +35|배당금 지급 · 40금, 주주 만족도 +35",
                    [gain(-40), add(share, 35), put(cool, 12)],
                    gt("Gold", 39),
                ),
                row(
                    "Public relief · 30 private capital, mandate +35|민생 지원 · 민간 자본 30, 정당성 +35",
                    [add(pc, -30), add(mandate, 35), put(cool, 12)],
                    gt(pc, 29),
                ),
                row(
                    "Restructure · both +20, gold −10% for six turns|구조조정 · 양쪽 +20, 6턴 금 −10%",
                    [
                        add(share, 20),
                        add(mandate, 20),
                        bonus("Gold", -10) + " <for [6] turns>",
                        put(cool, 12),
                    ],
                ),
            ],
            join(eq(cool, 0), lt(share, 25)),
        )
        routes.append(
            row(
                "Post accounts|장부 결산",
                [call("Charter audit · " + name)],
                join(eq(cool, 0), lt(mandate, 25)),
            )
        )
    s = stories[i]
    route(
        s[0],
        intro + "|" + ko[intro],
        [
            row(
                f"Invest in {focus} · output +20%, unrest +3|{ko[focus]} 육성 · 생산량 +20%, 불만 +3",
                step(1) + sector(1) + [add(unrest, 3)],
            ),
            row(
                f"Invest in {other} · output +20%, confidence +3|{ko[other]} 육성 · 생산량 +20%, 신뢰 +3",
                step(1) + sector(2) + [add(trust, 3)],
            ),
        ],
        join(eq(stage, 0), gt("Era number", 0), gt(record, 4)),
    )
    firmkr = ["목재", "무역", "무역", "금융", "가공식품", "연료", "무역", "목재"][i]
    options = [
        row(
            "Invite investment · private capital +35, speculation +8|투자 유치 · 민간 자본 +35, 투기 +8",
            step(2)
            + [add(pc, 35), add(heat, 8)]
            + ([add(share, 12)] if company else []),
        ),
        row(
            "Public works · living target +3, unrest −5|공공 사업 · 생활 목표 +3, 불만 −5",
            step(2)
            + [put("National Welfare", 1), add(unrest, -5)]
            + ([add(mandate, 12)] if company else []),
        ),
    ]
    # The concession is free only once and occupies a regular firm slot.
    options.insert(
        0,
        row(
            f"Charter a {firm} company · 80 equity, speculation +10|{firmkr} 기업 설립 · 자기자본 80, 투기 +10",
            step(2)
            + [
                put(firm + " Firm Owner", 2 if i == 5 else 1),
                put(firm + " Firm Funds", 80),
                put(firm + " Firm Scale", 1),
                put(firm + " Firm Margin", 50),
                inc("Company Count", 1, 5),
                add(heat, 10),
            ],
            join(
                lt("Company Count", 5),
                eq(firm + " Firm Owner", 0),
                gt(firm + " Firm Sites", 0),
            ),
        ),
    )
    route(
        s[1],
        f"An operating site and an open slot allow a {firm} charter. Choose a development plan.|해당 시설과 빈자리가 있으면 {firmkr} 기업을 설립할 수 있습니다. 발전 계획을 정하세요.",
        options,
        join(eq(stage, 1), gt("Era number", 1), gt(score, 1)),
    )
    risk = [
        lt("Available Furs", 1),
        gt(unrest, 29),
        gt(heat, 49),
        gt("Wartime", 0),
        lt("Foodstuffs Price", 80),
        lt("Fuel Price", 90),
        gt("External Shock", 0),
        gt("Overload", 0),
    ][i]
    crisis = [
        (
            "Suspend trapping · approval −8, mandate +18, timber support for six turns|포획 중단 · 만족도 −8, 정당성 +18, 목재 6턴 지원",
            [add(share, -8), add(mandate, 18), put("Timber Support", 7)],
        ),
        (
            "Negotiate local command · reserves −10, fatigue −15, mandate +15|현지 지휘권 협상 · 비축 최대 10 소모, 피로 −15, 정당성 +15",
            [add("Supply Reserve", -10), add("War Fatigue", -15), add(mandate, 15)],
        ),
        (
            "Freeze dividends · approval −15, speculation −25|배당 동결 · 만족도 −15, 투기 −25",
            [add(share, -15), add(heat, -25)],
        ),
        (
            "Guarantee deposits · gold −8% for eight turns, confidence +15|예금 보장 · 8턴 금 −8%, 신뢰 +15",
            [bonus("Gold", -8) + " <for [8] turns>", add(trust, 15)],
        ),
        (
            "Open soup kitchens · relief for four turns, capital −15 at most|급식소 개방 · 4턴 구호, 민간 자본 최대 15 감소",
            [put("Relief Turns", "max(5,[Relief Turns])"), add(pc, -15)],
        ),
        (
            "Back chemicals · sector becomes chemicals, industry support for eight turns|화학 산업으로 특화 전환 · 산업 화학품 8턴 지원",
            sector(2) + [put("Industrial Chemicals Support", 9)],
        ),
        (
            "Air freight · production −8% for six turns, science +12% for six turns|항공 운송 · 6턴 생산력 −8%, 과학 +12%",
            [
                bonus("Production", -8) + " <for [6] turns>",
                bonus("Science", 12) + " <for [6] turns>",
            ],
        ),
        (
            "Convene the diet · political power +15, gold −5% for six turns|대표 회의 소집 · 정치력 +15, 6턴 금 −5%",
            [inc("Political Power", 15, 120), bonus("Gold", -5) + " <for [6] turns>"],
        ),
    ][i]
    route(
        s[2],
        "Contracts are under pressure. Who should bear the losses?|계약 이행이 위태롭습니다. 손실을 누가 부담할까요?",
        [
            row(crisis[0], step(3) + crisis[1]),
            row(
                "Public guarantee · 60 gold, confidence +8|정부 보증 · 60금, 신뢰 +8",
                step(3)
                + [gain(-60), add(trust, 8)]
                + ([add(mandate, 10)] if company else []),
                gt("Gold", 59),
            ),
            row(
                "Write down assets · private capital −20 at most, unrest +4|자산 상각 · 민간 자본 최대 20 감소, 불만 +4",
                step(3)
                + [add(pc, -20), add(unrest, 4)]
                + ([add(share, -15)] if company else []),
            ),
        ],
        join(eq(stage, 2), risk),
    )
    route(
        s[3],
        f"Choose a lasting direction. The selected sector receives a single 20% bonus.|장기 노선을 선택하세요. 선택한 산업에만 20% 증산이 적용됩니다.",
        [
            row(
                f"Concentrate on {focus} · production +5%, gold +3%, speculation +15|{ko[focus]} 집중 · 생산력 +5%, 금 +3%, 투기 +15",
                step(4) + sector(1) + [put("Legacy Choice", 1), add(heat, 15)],
            ),
            row(
                f"Diversify into {other} · science +7%|{ko[other]} 다각화 · 과학 +7%",
                step(4) + sector(2) + [put("Legacy Choice", 2)],
            ),
        ],
        join(gt(stage, 1), lt(stage, 4), gt("Era number", 3), gt(score, 1)),
    )
    dispatch = "Charter dispatch " + name
    events.append(
        dict(
            name=dispatch,
            presentation="None",
            uniques=["Only the first available choice is offered"],
            choices=routes,
        )
    )
    rules.append(
        call(
            dispatch,
            join(
                "<upon turn end>",
                civ,
                gt("Cities", 0),
                eq(wait, 0),
                gt("National Window", 0),
                eq("Agenda Conflict", 0),
                eq("Next Incident", 0),
                eq("Depression Turns", 0),
                eq("Investor Cooldown", 0),
                eq("Ledger Pending", 0),
            ),
        )
    )
for k, v in [
    ("ModOptions", dict(uniques=["Mod requires [CivicLedger]"])),
    ("Nations", nations),
    ("Buildings", buildings),
    ("Units", units),
    ("Events", events),
    ("TileResources", stock),
    ("GlobalUniques", dict(name="Global Uniques", uniques=rules)),
]:
    if isinstance(v, list):
        assert len({entry["name"] for entry in v}) == len(v)
    save(k, v)
(out / "translations/Korean.properties").write_text(
    "".join(f"{k} = {v}\n" for k, v in ko.items()), encoding="utf-8"
)
