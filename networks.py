"""Loaded by build.py. The core reserves current production, then the
national ledger pays only actual deliveries and orders the next batch."""

keys = """Peak 최고 발전도
Base 산업 기반
Site 입지 점수
Results 최근 실적
Skill 산업 경쟁력
Volume 특화 활동량
Gross 특화 매출
Paid 특화 순수입
Cost 영업 비용
Units 특화 판매량
Limit 구매 한도
Market 시장 접근
Law 산업법
Code 경제법
Mode 운영 방침
Enterprise 전용 기업
Link 본국 관계
Rate 송금 방침
Carry 송금 잔여
Fraction 배당 잔여
Dues 본국 송금
Status 자치 단계
Dividend 배당
Payout 배당액
Previous 직전 수익
Welfare 직전 생활
Animal 야생동물
Catch 원피 수집
Sale 출고 방침
Process 가공 횟수
Local 지역 판매
Army 회사 주둔군
Holding 상품 비축
Price 계약 단가
Term 계약 잔여
Share 시장 지배율
Deposits 해외 예금
Reserve 지급준비율
Risk 인출 압력
Flow 유입
Fund 국부펀드 잔액
Investment 전환 투자
Stake 적립액
Explore 탐사 기금
Transit 환적 화물
Union 연맹 결속
Members 회원 도시
Final 최종 노선
Timer 산업 사건 유예
Shock 위기 지표
Aid 본국 지원 유예
Home 본국 판매
Toll 회원 회비
Boost 주문 특혜
Ready 계약대기
Change 제도 변경 유예"""


def K(k):
    return "Charter " + k


for line in keys.splitlines():
    key, label = line.split(" ", 1)
    resource(K(key), label)
for day in range(1, 11):
    resource(K("Day " + str(day)), str(day) + "회 실적")
for k, label in [
    ("Pelts", "원피 재고"),
    ("Cold", "냉장 저장량"),
    ("Crude", "탐사 공급"),
    ("Staff", "추가 인력 비율"),
    ("Lines", "도시국가 증설 비율"),
    ("Service", "특화 서비스 부가가치"),
    ("Prestige", "명품 품질 지원"),
]:
    tr(K(k), label)


def E(k, n):
    return f"min(1,max(0,1-abs([{K(k)}]-{n})))"


def Y(s):
    return f"min(1,max(0,{s}))"


def B(k):
    return f"[[{k}] Buildings]"


def T(k):
    return f"[Researched [{k}] Technologies]"


def gate(k, n):
    return gt(K(k), n - 1)


def is_(k, n):
    return eq(K(k), n)


def P(k, v, *c):
    return put(K(k), v, join(*c))


def I(k, v, *c):
    return inc(K(k), v, 100, join(*c))


def V(k):
    return "[" + K(k) + "]"


def switchval(k, values):
    return "(" + "+".join(str(v) + "*" + E(k, j) for j, v in enumerate(values)) + ")"


def cash(value, credit):
    return [
        put("Cash Clearing", value),
        call("Port credit" if credit else "Port debit", gt("Cash Clearing", 0)),
    ]


def choice(text, ops, *conditions):
    return row(
        text,
        ops + [put(pending, 0)],
        join("<for [Human player] Civilizations>", *conditions),
    )


def back(dest):
    return row(
        "Back to industry|산업 보고서로",
        [call(dest, "<for [Human player] Civilizations>")],
    )


def controls(k, labels, cost=0, guard="", locked=()):
    r = []
    for n, label in enumerate(labels.split(";")):
        en, kr = label.split("|")
        r.append(row("Active · " + en + "|현재 · " + kr, [put(pending, 0)], is_(k, n)))
        c = choice(
            label,
            [P(k, n)]
            + ([inc("Political Power", -cost, 120), P("Change", 5)] if cost else []),
            guard,
            gt("Political Power", cost - 1) if cost else "",
            is_("Change", 0) if cost else "",
            locked[n] if locked else "",
        )
        c["uniques"].insert(0, "Unavailable " + is_(k, n) + " <hidden from users>")
        r.append(c)
    return r


firms = [
    "Northern Fur Company|북방 모피 무역회사",
    "Eastern Textiles|동방 직물회사",
    "Amsterdam Mercantile|암스테르담 상품회사",
    "Swiss International Bank|스위스 국제은행",
    "Pampas Agribusiness|팜파스 농축산회사",
    "Aramco|아람코",
    "Singapore Port Authority|싱가포르 항만회사",
    "Hanseatic Guild|한자 상업조합",
]
laws = [
    (
        "Trapping|포획 규제법",
        "Seasonal · stock +1|계절제 · 개체 +1;Free · hides +1|자유 포획 · 원피 +1;Permits · price +1|허가제 · 단가 +1;Protection · stock +3|보호구역 · 개체 +3",
    ),
    (
        "Local rule|현지 통치법",
        "Local council · mandate +1|지방 의회 · 정당성 +1;Direct rule · capacity +3|직접 통치 · 한도 +3",
    ),
    (
        "Monopoly|상품 독점법",
        "Competition · speculation −1|경쟁 허용 · 투기 -1;Cartel · price +2|독점 · 단가 +2",
    ),
    (
        "Bank secrecy|은행 비밀보장법",
        "Disclosure · confidence +1|공개 · 신뢰 +1;Confidential · inflow +4|비밀 보장 · 유입 +4",
    ),
    (
        "Land rights|토지 소유법",
        "Family farms · unrest −1|가족 농장 · 불만 -1;Estates · orders +3|대농장 · 계약 +3",
    ),
    (
        "Oil concessions|석유 개발권법",
        "State wells · fund +2 on sale|국영 · 판매 시 기금 +2;Private wells · price +1|민영 · 단가 +1",
    ),
    (
        "Free port|자유항법",
        "Customs · revenue +1 on cargo|세관 · 화물 처리 시 수입 +1;Free port · traffic +4|자유항 · 물동량 +4",
    ),
    (
        "City autonomy|회원 도시 자치법",
        "Assembly · cohesion +1|회의제 · 결속 +1;Central rule · orders +4|중앙집권 · 주문 +4",
    ),
]
codes = [
    (
        "Trading rights|교역권법",
        "Exclusive · home +3|본사 독점 · 본국 한도 +3;Free trade · local +2|자유 무역 · 지역 한도 +2;Shared · mandate +1|공동 교역 · 정당성 +1",
    ),
    (
        "Company army|회사군 조직법",
        "Militia · cost −2|민병대 · 비용 -2;Regulars · influence +4|정규군 · 영향력 +4",
    ),
    (
        "Equity|주식 거래법",
        "Prudent · speculation −2|건전 거래 · 투기 -2;Leverage · inventory +10|차입 거래 · 비축 +10",
    ),
    (
        "Bank reserves|지급준비금법",
        "Reserve 40%|준비율 40%;Reserve 20%|준비율 20%;Reserve 60%|준비율 60%",
    ),
    (
        "Farm exports|농산물 수출법",
        "Food security · storage +10|식량 안보 · 저장 +10;Premium sales · price +1|고가 수출 · 단가 +1",
    ),
    (
        "Rent sharing|자원 수익 분배법",
        "Social dividend · unrest −1|국민 배당 · 불만 -1;Reinvest · fund +2 on sale|재투자 · 판매 시 기금 +2",
    ),
    (
        "Foreign workers|외국인 노동자법",
        "Training · science +3%|교육 · 과학 +3%;Migration · staffing +10%|이민 · 인력 +10%",
    ),
    (
        "Common tariff|공동 관세법",
        "Open market · cohesion +1|공동 시장 · 결속 +1;Duty · income +2 on sales|관세 · 판매 시 수입 +2",
    ),
]
modes = [
    "Normal · 100%|일반 포획 · 100%;Rest · 0%, stock +6|휴렵 · 0%, 개체 +6;Protect · 70%, stock +2|보호 · 70%, 개체 +2;Intensive · 150%, stock −3|집중 · 150%, 개체 -3;Unlimited · 200%, stock −7|무제한 · 200%, 개체 -7",
    "Textile orders|직물 주문;Ammunition orders|탄약 주문;Local orders · mandate +1|지역 주문 · 정당성 +1",
    "Buy low and resell|저가 매입·재판매;Accumulate|상품 매입;Sell holdings|상품 매도;Hold|비축 유지",
    "Bonds · low risk|국채 · 저위험;Cash · no yield|현금 보유 · 무수익;Industry credit|산업 대출;Offshore · high risk|해외 투자 · 고위험",
    "Grain · bulk|장기 곡물 공급;Food · premium|단기 고급 식품;Relief · fame|구호 식량 · 명성;Cold chain · processed|냉장 가공식품 계약",
    "Save 30%|30% 적립;Save 10%|10% 적립;Save 50%|50% 적립;Save 70%|70% 적립",
    "Transshipment|환적 우선;Financial hub · capital|금융 허브 · 자본;Technology · research|기술 허브 · 연구",
    "Standard dues|표준 회비;No dues · cohesion +2|회비 면제 · 결속 +2;High dues · cohesion −3|높은 회비 · 결속 -3",
]
finals = [
    "Fur monopoly|북방 교역 독점;Northern mills|북방 가공 산업;Frontier society|개척지 자치",
    "Trade empire|무역 제국;Territorial rule|영토 지배;Local industry|현지 산업화",
    "Spice monopoly|향신료 독점;World exchange|세계 상품 거래소;Investment houses|투자 기업",
    "Safe haven|안전 자산;Global finance|국제 금융;Precision industry|정밀 산업",
    "World granary|세계의 곡창;Premium ranches|고급 축산업;Agroindustry|농업 기반 산업화",
    "Petroleum power|석유 패권;Global fund|국제 펀드;Beyond oil|탈석유",
    "Global port|세계 환적항;International banking|국제 금융 도시;Tech island|첨단 기술 도시",
    "Free cities|자유 도시 연맹;Federation|연방 국가;Maritime power|해상 무역 패권",
]


def milestones(i, name):
    r = []
    for j, (en, kr, stat, local) in enumerate(
        [
            ("Commercial leadership", "상업", "Gold", "금"),
            ("Industrial leadership", "산업", "Production", "생산력"),
            ("Innovation", "혁신", "Science", "과학"),
        ],
        1,
    ):
        rules.append(
            bonus(stat, 8, join(f"<for [{name}] Civilizations>", is_("Final", j)))
        )
    key = "Leadership of " + name
    rows = []
    for j, label in enumerate(finals[i].split(";"), 1):
        a, b = label.split("|")
        rows.append(
            row(
                a
                + " · "
                + ["Gold", "Production", "Science"][j - 1]
                + " +8%|"
                + b
                + " · "
                + ["금", "생산력", "과학"][j - 1]
                + " +8%",
                [P("Final", j), put(wait, 12)],
            )
        )
    event(
        key + "|" + ko[name] + " 세계적 위상",
        "Select a permanent legacy.|영구적으로 유지할 최종 특화를 고르세요.",
        rows,
    )
    r.append(
        row(
            "Post accounts|장부 결산",
            [call(key)],
            join(gate("Peak", 100), is_("Final", 0), gt(stage, 3)),
        )
    )
    if i < 3:
        key = "Constitution of " + name
        event(
            key + "|" + ko[name] + "의 지위",
            "Determine the future of the charter.|독립하면 본국 거래와 주주 의무가 종료됩니다.",
            [
                row(
                    "Monopoly · quota +4|독점 유지 · 본국 한도 +4",
                    [P("Status", 1), put(wait, 12)],
                ),
                row(
                    "Autonomy · half dues and home quota|자치 · 송금과 본국 한도 절반",
                    [P("Status", 2), put(wait, 12), add(mandate, 10)],
                ),
                row(
                    "Independence · production +8%, confidence −15|독립 · 생산력 +8%, 신뢰 -15",
                    [P("Status", 3), put(wait, 12), add(trust, -15), put(share, 55)],
                ),
            ],
        )
        r.append(
            row(
                "Post accounts|장부 결산",
                [call(key)],
                join(is_("Status", 0), gt(stage, 3), gate("Peak", 60)),
            )
        )
    return r


def incidents(i, name):
    risks = [
        "Trapping grounds depleted|포획지 고갈",
        "Company unrest|회사군과 현지인 갈등",
        "Exchange panic|상품 거래소 투매",
        "Bank run|예금 인출 쇄도",
        "Crop price collapse|곡물 가격 폭락",
        "Oil shock|연료 가격 폭락",
        "Transit disruption|환적 항로 차질",
        "League defections|회원 도시 이탈",
    ]
    booms = [
        "European fur craze|유럽 모피 유행",
        "Royal bulk order|왕실 대량 주문",
        "Spice rush|향신료 열풍",
        "Safe haven inflows|안전 자산 유입",
        "International grain tender|국제 곡물 입찰",
        "New oil field|신규 유전 발견",
        "Shipping route expansion|신규 항로 개통",
        "New trading towns|신규 교역 도시",
    ]
    end = [P("Timer", 24), put(wait, 5)]
    repair = [
        I("Animal", 25),
        inc(unrest, -15),
        inc(heat, -20),
        inc("Credit Score", 15),
        put("Foodstuffs Support", 8),
        put("Fuel Support", 8),
        inc(trust, 15),
        I("Union", 25),
    ][i]
    key = pair(risks[i])
    event(
        risks[i],
        "Protect the industry or accept a contraction?|위기 대응에 투자하거나 위축을 감수하세요.",
        [
            row(
                "Stabilize for 30 gold|30금으로 산업 안정화",
                end + [gain(-30), repair],
                gt("Gold", 29),
            ),
            row(
                "Reduce exposure · confidence −6|위험 축소 · 신뢰 -6",
                end + [inc(trust, -6), inc(pc, -10, 999)],
            ),
        ],
    )
    success = pair(booms[i])
    event(
        booms[i],
        "Put the surplus to work.|호황 수익의 사용처를 정하세요.",
        [
            row("Retain 25 capital|민간 자본 25 유보", end + [inc(pc, 25, 999)]),
            row(
                "Reputation +10 and eight turns of support|명성 +10, 8턴 지원",
                end + [inc("Craft Fame", 10), P("Boost", 9)],
            ),
        ],
    )
    return [
        row(
            "Post accounts|장부 결산",
            [call(title)],
            join(is_("Timer", 0), gt(stage, 2), condition),
        )
        for title, condition in [
            (key, gate("Shock", 40)),
            (success, gate("Results", 32)),
        ]
    ]


def network(i, name, facility, firm, report, desc, focus, other):
    company = i < 3
    civ = f"<for [{name}] Civilizations>"
    ai = "<for [AI player] Civilizations>"
    f = B(facility)
    desk = "Review " + report

    def page(title, body, rows):
        en, kr = title.split("|")
        dest = name + " " + en
        event(dest + "|" + ko[name] + " " + kr, body, rows + [back(desk)])
        return row(title, [call(dest, "<for [Human player] Civilizations>")])

    def info(*items):
        return [r for k, n, step in items for r in tier(K(k), n, step)]

    top = info(("Peak", 100, 1), ("Units", 60, 1), ("Gross", 480, 1), ("Paid", 480, 1))
    stats = (
        info(
            ("Base", 20, 1),
            ("Site", 20, 1),
            ("Results", 40, 1),
            ("Skill", 20, 1),
            ("Volume", 40, 1),
            ("Service", 150, 5),
            ("Prestige", 1, 1),
        )
        + tier(stage, 4)
        + tier(wait, 12)
    )
    for j, prod in enumerate([focus, other], 1):
        stats.append(
            row(f"Sector · {prod}|특화 · {ko[prod]}", [put(pending, 0)], eq(policy, j))
        )
    top.insert(
        0,
        page(
            "Score and history|발전도와 경제사",
            "Peak milestones persist. At 80 current points production rises 5%.|최고점 해금은 유지됩니다. 현재 80점 이상이면 생산력 +5%.",
            stats,
        ),
    )
    branch = []
    for n, (label, labels), k in [(20, laws[i], "Law"), (60, codes[i], "Code")]:
        a, b = label.split("|")
        branch.append(row(f"{a} · peak {n}|{b} · 최고 {n}점", [put(pending, 0)]))
        for c in controls(k, labels, 20, gate("Peak", n)):
            c["uniques"].insert(
                0, "Only available " + gate("Peak", n) + " <hidden from users>"
            )
            branch.append(c)
    branch += info(("Change", 5, 1))
    title = firms[i]
    a, b = title.split("|")
    branch += [
        row(
            a + " · chartered|" + b + " · 전용 기업 운영",
            [put(pending, 0)],
            gate("Enterprise", 1),
        ),
        choice(
            a + " · convert existing firm|" + b + " · 기존 기업 전환",
            [P("Enterprise", 1)],
            gate("Peak", 40),
            is_("Enterprise", 0),
            gt(firm + " Firm Owner", 0),
        ),
        choice(
            a + " · 80 capital|" + b + " 설립 · 민간 자본 80",
            [
                P("Enterprise", 1),
                inc(pc, -80, 999),
                put(firm + " Firm Owner", 2 if i == 5 else 1),
                put(firm + " Firm Funds", 80),
                put(firm + " Firm Scale", 1),
                put(firm + " Firm Margin", 50),
                inc("Company Count", 1, 5),
            ],
            gate("Peak", 40),
            gt(pc, 79),
            gt(firm + " Firm Sites", 0),
            lt(firm + " Firm Owner", 1),
            lt("Company Count", 5),
        ),
    ]
    top.insert(
        0,
        page(
            "Charter laws and firm|전용 법률과 기업",
            "Changes cost 20 political power. Wait five turns. Firm needs 40 peak, a site and a free slot.|개정은 정치력 20, 대기 5턴. 기업 설립은 최고 40점·시설·빈 슬롯 필요. 기존 동종 기업은 전환 가능.",
            branch,
        ),
    )
    ops = [
        put(pending, 0),
        inc(wait, -1),
        inc(cool, -1),
        put("National Identity", 35 + i),
    ]

    def init(k, v):
        ops.append(P(k, v, eq(record, 0)))

    init("Link", 60)
    init("Animal", 100)
    init("Union", 75)
    if company:
        ops += [put(k, 55, eq(record, 0)) for k in [share, mandate]]
        rules.append(bonus("Production", 8, join(civ, is_("Status", 3))))
    ops += [inc(record, 1, 9999)] + [
        I(k, -1) for k in ["Timer", "Term", "Change", "Aid", "Boost"]
    ]
    ops += [
        P(k, 0)
        for k in [
            "Cost",
            "Gross",
            "Paid",
            "Volume",
            "Units",
            "Home",
            "Local",
            "Service",
            "Receipts",
            "Stake",
            "Prestige",
            "Dues",
            "Payout",
        ]
    ]
    ops += [
        P("Enterprise", 0, lt(firm + " Firm Owner", 1)),
        P("Enterprise", 1, gate("Peak", 40), gt(firm + " Firm Owner", 0)),
        P("Market", "(1-[Trade Pause])*" + Y("[Trade Exposure]")),
        P("Base", f"min(20,5*{f}+2*min(5,[{firm} Firm Sites]))"),
    ]
    # A permit is evaluated when ordering. Market access is checked again on delivery.
    company_bonus = Y(f"[{firm} Firm Operating]") + "*[Charter Enterprise]"
    expert = "(" + company_bonus + ")"
    law = E("Law", 1)
    code = E("Code", 1)
    L = Y("[Charter Peak]-19")
    H = Y("[Charter Peak]-59")
    rank = Y("[Charter Reach]-79")

    def order(product, qty):
        ops.append(
            put(product + " Charter Order", f"max(0,min(30,{qty}))*[Charter Market]")
        )

    def sale(product):
        return "[" + product + " Charter Filled]"

    if i in [1, 2, 4, 5, 6, 7]:
        ops.append(P("Mode", 0, ai, eq(record, 1)))
    action = controls(
        "Mode",
        modes[i],
        locked=["", "", "", gate("Peak", 20), gate("Peak", 20)] if i == 0 else (),
    )
    if company:
        ops += [
            P(
                "Limit",
                f"min(24,3+2*[Era number]+max(0,[Era number]-1)+2*{f}+2*{expert}+2*{rank}+2*{Y('[Charter Boost]')}+4*{E('Status',1)})",
            ),
            P(
                "Limit",
                "floor([Charter Limit]*(50+25*"
                + Y("[Charter Link]-19")
                + "+25*"
                + Y("[Charter Link]-39")
                + "+15*"
                + Y("[Charter Link]-69")
                + "+15*"
                + Y("[Charter Link]-89")
                + ")/100)",
            ),
            P("Limit", "floor([Charter Limit]/2)", is_("Status", 2)),
            P("Limit", 0, is_("Status", 3)),
        ]
        home = (
            info(
                ("Link", 100, 1),
                ("Home", 50, 1),
                ("Dues", 150, 1),
                ("Payout", 60, 1),
                ("Aid", 20, 1),
            )
            + tier(share, 100)
            + tier(mandate, 100)
        )
        home.extend(
            [
                choice(
                    "Request supplies · relations −5|본국 보급 8 요청 · 관계 -5",
                    [inc("Supply Reserve", 8), I("Link", -5), P("Aid", 12)],
                    gate("Link", 50),
                    is_("Aid", 0),
                    lt("Charter Status", 3),
                ),
                choice(
                    "Fulfil commission · pay 30 capital, relations +15|본국 특별 위탁 · 민간 자본 30, 관계 +15",
                    [inc(pc, -30, 999), I("Link", 15), P("Aid", 10)],
                    gt(pc, 29),
                    is_("Aid", 0),
                    lt("Charter Status", 3),
                ),
            ]
        )
        home += controls(
            "Rate",
            "Standard · 20%|표준 송금 20%;Generous · 35%|적극 송금 35%;Minimum · 10%|최소 송금 10%;Suspend · relations −4|송금 중단 · 관계 -4",
            guard=lt(K("Status"), 3),
        )
        home += controls(
            "Dividend",
            "Retain profit|사내 유보;Dividend 10%|배당 10%;Dividend 25%|배당 25%",
            guard=lt(K("Status"), 3),
        )
        home.append(
            choice(
                "Request 30 capital · relations −10|본국 자본 30 요청 · 관계 -10",
                [inc(pc, 30, 999), I("Link", -10), P("Aid", 20)],
                is_("Aid", 0),
                gate("Link", 70),
                lt(K("Status"), 3),
            )
        )
        for j, t in enumerate(
            [
                "Chartered|특허 기업",
                "Monopoly|독점 유지",
                "Autonomy|자치",
                "Independent|독립",
            ]
        ):
            home.append(row(t, [put(pending, 0)], is_("Status", j)))
        top.insert(
            0,
            page(
                "Home office|본국과 주주",
                "Profit is shared after costs. Low relations reduce orders. Independent firms owe nothing.|영업비 차감 후 송금·배당. 본국 관계가 나쁘면 주문 감소. 독립 시 송금·배당 종료.",
                home,
            ),
        )
    if i == 0:
        source = "2*[Available Furs]+[Available Deer]+floor(([Worked [Tundra] Tiles]+[Worked [Snow] Tiles])/2)"
        quality = "[Charter Animal]-79"
        ops += [
            P("Hide Mode", 1),
            P("Mode", 2, ai, lt(K("Animal"), 65)),
            P("Mode", 0, ai, gate("Animal", 85)),
            P(
                "Catch",
                f"1+{f}+3*[Available Furs]+2*[Available Deer]+floor(([Worked [Tundra] Tiles]+[Worked [Snow] Tiles])/3)+{law}",
            ),
            P(
                "Catch",
                "floor([Charter Catch]*"
                + switchval("Mode", [100, 0, 70, 150, 200])
                + "*(20+30*"
                + Y("[Charter Animal]-19")
                + "+25*"
                + Y("[Charter Animal]-39")
                + "+15*"
                + Y("[Charter Animal]-59")
                + "+10*"
                + Y("[Charter Animal]-79")
                + ")/10000)",
            ),
            I(
                "Animal",
                switchval("Mode", [0, 6, 2, -3, -7])
                + "+"
                + L
                + "*"
                + switchval("Law", [1, 0, 0, 3]),
            ),
            P("Pelts", f"min(30+15*{f},[Charter Pelts]+[Charter Catch])"),
            P(
                "Limit",
                "[Charter Limit]+3*" + H + "*" + E("Code", 0),
                lt(K("Status"), 3),
            ),
            P("Sale", 2, ai, gt("[Tailor House] Buildings", 0), gate("Pelts", 14)),
            P("Sale", 0, ai, lt(K("Pelts"), 7)),
            P("Process", 0),
            P(
                "Process",
                "min(3,floor([Charter Pelts]/2))",
                is_("Sale", 1),
                gt("[Textile Workshop] Buildings", 0),
            ),
            P(
                "Process",
                "min(3,floor([Charter Pelts]/3))",
                is_("Sale", 2),
                gt("[Tailor House] Buildings", 0),
            ),
            P("Cloth", "2*[Charter Process]*" + E("Sale", 1)),
            P("Tailor", "2*[Charter Process]*" + E("Sale", 2)),
            P("Pelts", "[Charter Pelts]-[Charter Process]*(2+" + E("Sale", 2) + ")"),
            P(
                "Holding",
                "max(0,[Charter Pelts]-2*" + Y("1-abs([Craft 1 Item]-60)") + ")",
            ),
            P(
                "Home",
                "min([Charter Holding],[Charter Limit])*[Charter Market]",
                lt(K("Sale"), 3),
            ),
            P(
                "Local",
                "min([Charter Holding]-[Charter Home],[Craft Ports]+2*"
                + code
                + "*"
                + Y("[Craft Ports]")
                + ")*[Charter Market]",
                lt(K("Sale"), 3),
            ),
            P("Units", "[Charter Local]+[Charter Home]"),
            P("Pelts", "[Charter Pelts]-[Charter Units]"),
            P(
                "Gross",
                "[Charter Home]*(2+" + E("Law", 2) + "+" + rank + ")+[Charter Local]",
            ),
            P(
                "Volume",
                "[Charter Units]+[Charter Process]+[Timber Shipped]+[Luxury Clothes Shipped]",
            ),
            inc(pc, 1, 999, gt("Available Furs", 0)),
            inc(mandate, 1, 100, is_("Code", 2)),
            inc(mandate, -1, 100, gate("Mode", 3)),
        ]
        action += controls(
            "Sale",
            "Sell hides|원피 판매;Tan · 2 hides to 2 clothing|가죽 가공 · 원피 2 → 의류 2;Tailor · 3 hides to 2 luxury clothes|고급 가공 · 원피 3 → 고급 의류 2;Store hides|비축",
            locked=[
                "",
                gt("[Textile Workshop] Buildings", 0),
                gt("[Tailor House] Buildings", 0),
                "",
            ],
        )
        action += info(
            ("Animal", 100, 1),
            ("Catch", 60, 1),
            ("Pelts", 200, 1),
            ("Process", 3, 1),
            ("Local", 40, 1),
        )
        tip = "One base hide. Home buys at two gold. Remaining hides sell locally for one. Processing precedes sales.|기본 원피 1. 본국 기본 2금, 접촉한 평화 도시국가에 잔량 1금 판매. 가공 후 판매. 집중 포획은 최고 20점부터."
    elif i == 1:
        source = "[Charter Army]+[Available Cotton]+[Available Silk]+[Available Spices]+[Available Sugar]+[Trade Partners]"
        quality = "[Available Cotton]+[Available Silk]+[Available Dyes]-1"
        ops += [
            P("Army", f"min(10,[[Company Sepoy] Units]+min([Cities],{f})+4*{code})"),
            P("Units", sale("Clothing") + "+" + sale("Ammunition")),
            P("Home", "[Charter Units]", lt(K("Status"), 3)),
            P("Gross", "2*" + sale("Clothing") + "+4*" + sale("Ammunition")),
            P(
                "Cost",
                "min([Charter Gross],max(0,[[Company Sepoy] Units]-2*"
                + H
                + "*"
                + E("Code", 0)
                + "))",
            ),
            P(
                "Volume",
                "[Charter Units]+[Clothing Shipped]+[Ammunition Shipped]+min(3,[[Company Sepoy] Units])",
            ),
            inc(mandate, L + "*" + E("Law", 0) + "+" + E("Mode", 2)),
            inc("Supply Reserve", 1, 100, gate("Army", 3)),
            inc(mandate, -1, 100, gt("[Company Sepoy] Units", 5)),
        ]
        ops.append(P("Mode", "[Wartime]", ai))
        for n, prod in enumerate(["Clothing", "Ammunition"]):
            order(
                prod,
                "("
                + "[Charter Limit]+(3*"
                + law
                + "+[Charter Army])*(1-"
                + E("Status", 3)
                + ")+[Craft Ports]*"
                + E("Status", 3)
                + ")"
                + "*"
                + (E("Mode", 1) if n else "(1-" + E("Mode", 1) + ")"),
            )
        action += info(("Army", 10, 1))
        tip = "Surplus clothing pays 2, ammunition 4. Sepoys extend authority but cost gold from revenue.|잉여 의류 2금, 탄약 4금. 세포이는 지배력과 유지비를 늘립니다."
    elif i == 2:
        source = "2*[Available Spices]+[Trade Partners]+[[Harbor] Buildings]+[Trade Firm Overseas]"
        quality = "[Charter Share]-39"
        ops += [
            P(
                "Price",
                "max(2,min(10,floor([Pleasure Goods Price]/20)))",
                is_("Term", 0),
            ),
            P(
                "Flow",
                "min(3,max(0,12+10*"
                + code
                + "-[Charter Holding]),floor(max(0,[Gold]-50)/2))*[Charter Market]",
                is_("Mode", 1),
            ),
            P("Flow", 0, gate("Mode", 2)),
            P(
                "Flow",
                "min(2,max(0,12+10*"
                + code
                + "-[Charter Holding]),floor(max(0,[Gold]-50)/2))*[Charter Market]*"
                + Y("91-[Pleasure Goods Price]"),
                is_("Mode", 0),
            ),
            P("Units", sale("Pleasure Goods")),
            P(
                "Local",
                "min([Charter Holding],max(0,[Charter Limit]+[Craft Ports]-[Charter Units]))*[Charter Market]*("
                + E("Mode", 2)
                + "+"
                + E("Mode", 0)
                + "*"
                + Y("[Pleasure Goods Price]-109")
                + ")",
            ),
            P("Holding", "[Charter Holding]+[Charter Flow]-[Charter Local]"),
            P("Cost", "2*[Charter Flow]"),
            P("Home", "min([Charter Units]+[Charter Local],[Charter Limit])"),
            P(
                "Gross",
                "([Charter Units]+[Charter Local])*([Charter Price]+2*" + law + ")",
            ),
            P(
                "Share",
                "min(100,floor(100*[Pleasure Goods Output]/max(1,[[Pleasure Goods Output] resource of [Major] Civilizations])))",
            ),
            P(
                "Volume",
                "[Charter Units]+[Charter Local]+[Pleasure Goods Shipped]+[Luxury Goods Shipped]",
            ),
            inc(
                heat,
                law + "*2-" + L + "*" + E("Law", 0) + "-2*" + H + "*" + E("Code", 0),
            ),
            inc(pc, 2, 999, gt("Trade Firm Listed", 0)),
        ]
        ops.extend(
            [
                P("Gross", "[Charter Gross]+floor([Charter Units]*[Charter Share]/50)"),
                inc(heat, 1, 100, gate("Share", 60)),
            ]
        )
        order("Pleasure Goods", "max(0,[Charter Limit]+[Craft Ports]-[Charter Local])")
        action += info(
            ("Share", 100, 1), ("Holding", 22, 1), ("Price", 10, 1), ("Term", 10, 1)
        ) + [
            choice(
                "Fix price for ten settlements|현재 단가 10회 고정",
                [P("Term", 11)],
                gate("Price", 1),
                is_("Term", 0),
            )
        ]
        tip = "Simulated commodity lots cost 2. Automatic buying below 91 and resale above 109. Price follows pleasure goods.|가상 상품 매입 2금. 기호품 시세 90 이하 자동 매입, 110 이상 판매. 비축분은 국내 생산에서 제외."
    elif i == 3:
        source = "floor([Credit Score]/25)+[[Bank] Buildings]+[Trade Partners]"
        quality = "[Credit Score]-74"
        ops += [
            P("Reserve", switchval("Code", [40, 20, 60])),
            P(
                "Flow",
                f"(2+2*[[Bank] Buildings]+4*{f}+2*[Trade Partners]+4*{law}+2*{expert})*(1-[Wartime])",
            ),
            P(
                "Risk",
                "min(100,max(0,45-[Credit Score]+25*[Wartime]+min(30,[War Fatigue])+10*"
                + E("Mode", 3)
                + "+15*"
                + code
                + "-15*"
                + E("Code", 2)
                + "))",
            ),
            P(
                "Deposits",
                "min(600,max(0,[Charter Deposits]+[Charter Flow]-floor([Charter Risk]/3)))",
            ),
            P(
                "Gross",
                "floor([Charter Deposits]*(100-[Charter Reserve])*"
                + switchval("Mode", [2, 0, 3, 4])
                + "/10000)",
            ),
            P(
                "Cost",
                "min(max(0,[Gold]),floor([Charter Risk]/10))",
                gt("Charter Risk", 39),
            ),
            P("Volume", "floor([Charter Deposits]/20)+[Charter Gross]"),
            P("Service", "2*[Charter Gross]"),
            inc(trust, L + "*" + E("Law", 0) + "-2*[Wartime]"),
            inc("Credit Score", -2, 100, gt("Charter Risk", 49)),
            P("Mode", 1, ai, gate("Risk", 40)),
            P("Mode", 0, ai, lt("Charter Risk", 20)),
        ]
        action += info(
            ("Deposits", 600, 10),
            ("Reserve", 60, 10),
            ("Risk", 100, 5),
            ("Flow", 100, 1),
        )
        tip = "Foreign deposits cannot be spent. Low credit or a long war causes withdrawals. Risk 40+ incurs losses.|예금은 국고와 분리됩니다. 신용 저하·장기전 시 유출, 위험 40부터 손실 발생."
    elif i == 4:
        source = "[Available Wheat]+[Available Cattle]+floor([Foodstuffs Surplus]/4)+[Available Salt]"
        quality = "[Charter Site]-11"
        ops += [
            P("Cold", f"min(60,10*{f}+10*{H}*{E('Code',0)})"),
            P("Limit", f"min(24,2+2*{f}+[Era number]+3*{law}+3*{expert})"),
            P("Units", sale("Foodstuffs") + "+" + sale("Processed Food")),
            P("Price", switchval("Ready", [1, 4, 0, 3]) + "+" + code),
            P("Gross", "[Charter Units]*[Charter Price]"),
            P(
                "Volume",
                "[Charter Units]+[Foodstuffs Shipped]+[Processed Food Shipped]",
            ),
            inc("Craft Fame", 2, 100, join(is_("Ready", 2), gate("Units", 1))),
            inc(pc, 2, 999, gate("Gross", 4)),
            inc(unrest, -1, 100, join(gate("Peak", 20), is_("Law", 0))),
        ]
        ops.append(P("Mode", "3*" + Y("[Processed Food Surplus]-2") + "*" + Y(f), ai))
        order(
            "Foodstuffs", "[Charter Limit]*(" + E("Mode", 0) + "+" + E("Mode", 2) + ")"
        )
        order(
            "Processed Food",
            "floor([Charter Limit]/2)*"
            + E("Mode", 1)
            + "+min([Charter Limit],3*"
            + f
            + ")*"
            + E("Mode", 3),
        )
        action += info(("Cold", 60, 10), ("Price", 5, 1))
        tip = "Grain 1, premium 4 at half capacity, relief earns fame, chilled food 3. Mode changes apply to next delivery.|곡물 1금, 고급 가공식품 절반 한도 4금, 구호는 명성, 냉장 가공식품 3금. 변경은 다음 주문부터 적용."
    elif i == 5:
        source = (
            "2*[Available Oil]+floor([Fuel Output]/3)+min(3,[Worked [Desert] Tiles])"
        )
        quality = "[Charter Investment]-1"
        ops += [
            P("Explore", "min(100,[Charter Explore]+min(4,1+[Worked [Desert] Tiles]))"),
            P(
                "Crude",
                T("Biology") + "*" + Y("[Charter Explore]-79") + "*" + Y("1-[Oil]"),
            ),
            P("Limit", f"min(24,2+2*{f}+2*[Available Oil]+3*{expert})"),
            P("Units", sale("Fuel")),
            P("Price", "max(1,floor([Fuel Price]/35))+" + law),
            P("Gross", "[Charter Units]*[Charter Price]"),
            P(
                "Local",
                "min(4,[Worked [Desert] Tiles]+[Available Incense]+[Available Salt])*[Charter Market]",
                lt("Era number", 4),
            ),
            P(
                "Stake",
                "min(999-[Charter Fund],floor([Charter Gross]*"
                + switchval("Mode", [30, 10, 50, 70])
                + "/100))",
            ),
            P(
                "Fund",
                "min(999,[Charter Fund]+[Charter Stake]+2*("
                + L
                + "*"
                + E("Law", 0)
                + "+"
                + code
                + ")*"
                + Y("[Charter Units]")
                + ")",
            ),
            P("Gross", "[Charter Gross]+[Charter Local]"),
            P(
                "Volume",
                "[Charter Units]+[Fuel Shipped]+[Charter Local]+[Charter Investment]",
            ),
            inc(pc, 2, 999, gate("Units", 1)),
            inc(
                unrest,
                -1,
                100,
                join(gate("Peak", 60), is_("Code", 0), gate("Units", 1)),
            ),
            P(
                "Flow",
                "80*" + Y("[Charter Fund]-79") + "*" + Y("5-[Charter Investment]"),
                ai,
            ),
            I("Investment", 1, ai, gate("Flow", 80)),
            P("Fund", "[Charter Fund]-[Charter Flow]", ai),
        ]
        order("Fuel", "[Charter Limit]")
        for j in range(1, 6):
            rules.append(bonus("Science", j * 2, join(civ, is_("Investment", j))))
        action += info(
            ("Explore", 100, 5),
            ("Crude", 1, 1),
            ("Fund", 999, 10),
            ("Stake", 100, 1),
            ("Investment", 5, 1),
        ) + [
            choice(
                "Diversify · 80 fund for +2% science|산업 다각화 · 기금 80으로 과학 +2%",
                [P("Fund", "[Charter Fund]-80"), I("Investment", 1)],
                gate("Fund", 80),
                lt("Charter Investment", 5),
            ),
            choice(
                "Withdraw 50 gold|기금 50을 국고로 인출",
                [P("Fund", "[Charter Fund]-50"), gain(50)],
                gate("Fund", 50),
            ),
        ]
        tip = "Desert caravans before industry. Biology and 80 exploration supply one industrial oil when absent. Fund pays for research.|산업화 전 사막 대상 수입. 생물학·탐사 80 달성 시 석유가 없으면 산업용 1 공급. 기금으로 연구 투자."
    elif i == 6:
        source = "[Trade Partners]+max(0,4-[Cities])+[[Harbor] Buildings]+[Craft Ports]"
        quality = "[Charter Transit]-9"
        ops += [
            P("Lines", "50*max(0,4-[Cities])"),
            P(
                "Staff",
                "5*max(0,4-[Cities])+5*"
                + Y("4-[Cities]")
                + "+5*"
                + Y("2-[Cities]")
                + "+10*"
                + code,
            ),
            P(
                "Transit",
                f"min(60,[Trade Partners]+2*[Foreign Partners]+[Craft Ports]+3*[[Harbor] Buildings]+5*{f}+[Port Volume]+[Port Sales]+4*{law}+3*{expert})*[Charter Market]",
            ),
            P("Volume", "[Charter Transit]+[Craft Sales]"),
            P(
                "Gross",
                "floor([Charter Transit]*"
                + switchval("Mode", [3, 2, 1])
                + "/5)+"
                + L
                + "*"
                + E("Law", 0)
                + "*"
                + Y("[Charter Transit]"),
            ),
            P("Service", "2*[Charter Transit]"),
            inc(pc, "floor([Charter Transit]/4)", 999, is_("Mode", 1)),
            inc("Political Power", 1, 120, gt("Import Value", 0)),
        ]
        rules.extend(
            [
                bonus("Science", 3, join(civ, gate("Peak", 60), is_("Code", 0))),
                bonus("Science", 6, join(civ, is_("Mode", 2), gate("Transit", 6))),
            ]
        )
        action += info(("Transit", 60, 1), ("Lines", 150, 10), ("Staff", 35, 1))
        tip = "Transit pays fees, not goods. With 1/2/3 cities, extra line capacity +150/100/50%. Tech mode needs 6 cargo.|환적은 수수료만 받습니다. 도시 1/2/3개일 때 추가 라인 한도 +150/100/50%. 기술 방침은 화물 6부터 과학 +6%."
    else:
        source = (
            "[[Market] Buildings]+[[Harbor] Buildings]+[Craft Ports]+[Craft Friends]"
        )
        quality = "[Charter Members]-4"
        ops += [
            P(
                "Members",
                f"min([Cities],[[Market] Buildings],{f})+[Craft Ports]+[Craft Friends]",
            ),
            I(
                "Union",
                switchval("Mode", [0, 2, -3])
                + "+"
                + L
                + "*"
                + E("Law", 0)
                + "+"
                + H
                + "*"
                + E("Code", 0)
                + "-[Wartime]-"
                + law
                + "-"
                + Y("[Charter Members]-9"),
            ),
            P("Mode", 1, ai, lt(K("Union"), 40)),
            P("Mode", 0, ai, gate("Union", 80)),
            P(
                "Limit",
                f"min(24,floor(([Charter Members]+4*{law}+2*{expert})*(50+[Charter Union])/100))",
            ),
            P("Units", sale("Timber") + "+" + sale("Furniture")),
            P(
                "Toll",
                "min(12,[Charter Members])*"
                + switchval("Mode", [1, 0, 2])
                + "*[Charter Market]",
            ),
            P(
                "Gross",
                "[Charter Toll]+"
                + sale("Timber")
                + "+3*"
                + sale("Furniture")
                + "+2*"
                + code
                + "*"
                + Y("[Charter Units]"),
            ),
            P(
                "Volume",
                "[Charter Units]+[Charter Toll]+[Timber Shipped]+[Furniture Shipped]",
            ),
            P("Service", "[Charter Toll]"),
            inc(pc, 1, 999, gt("[Harbor] Buildings", 1)),
        ]
        order("Timber", "ceil([Charter Limit]/2)")
        order("Furniture", "floor([Charter Limit]/2)")
        action += info(("Union", 100, 1), ("Members", 100, 1), ("Toll", 24, 1))
        tip = "Markets paired nationally with offices, peaceful city-states and friends provide membership. Excessive dues erode cohesion.|전국 시장·상관 수 중 작은 값에 평화 도시국가와 우호국 가산. 과도한 회비는 결속을 낮춥니다."
    if i in (4, 5, 6, 7):
        ops.append(P("Volume", "[Charter Volume]+" + expert))
    if i == 7:
        ops.append(
            inc("Craft Fame", 1, 100, join(gate("Members", 5), gt("Craft Outlet", 0)))
        )
    if i == 3:
        ops.append(
            P("Gross", "[Charter Gross]+min(2,[Charter Boost])", gate("Deposits", 1))
        )
    if i in (4, 5, 6, 7):
        ops.append(
            P("Gross", "[Charter Gross]+min(2,[Charter Boost])", gate("Gross", 1))
        )
    if i == 5:
        ops.append(inc("Craft Fame", 1, 100, gate("Investment", 4)))
    # Deliveries credited here are not added a second time to GDP.
    ops += [P("Paid", "max(0,[Charter Gross]-[Charter Cost]-[Charter Stake])")]
    if company:
        # Carry fractions so two-gold daily sales still remit a fifth over time.
        ops += [
            P(
                "Carry",
                "[Charter Carry]+[Charter Paid]*"
                + switchval("Rate", [20, 35, 10, 0])
                + "*"
                + switchval("Status", [2, 2, 1, 0]),
            ),
            P("Dues", "floor([Charter Carry]/200)"),
            P("Carry", "[Charter Carry]-200*[Charter Dues]"),
            P(
                "Fraction",
                "[Charter Fraction]+([Charter Paid]-[Charter Dues])*"
                + switchval("Dividend", [0, 10, 25])
                + "*(1-"
                + E("Status", 3)
                + ")",
            ),
            P("Payout", "floor([Charter Fraction]/100)"),
            P("Fraction", "[Charter Fraction]-100*[Charter Payout]"),
            P("Paid", "[Charter Paid]-[Charter Dues]-[Charter Payout]"),
            I(
                "Link",
                switchval("Rate", [0, 2, -1, -4]),
                lt(K("Status"), 3),
                gate("Gross", 1),
            ),
            I("Link", 1, lt(K("Link"), 20), is_("Rate", 0)),
            P("Rate", 0, ai, lt("Charter Link", 40)),
            inc(
                share,
                Y("[Charter Paid]+[Port Sales]+[Craft Revenue]")
                + "+"
                + Y("[Charter Paid]-[Charter Previous]-2")
                + "+"
                + Y("[Charter Payout]")
                + "-"
                + Y("1-[Charter Gross]-[Port Sales]-[Craft Revenue]")
                + "-2*"
                + Y("[Depression Turns]"),
                100,
                join(gt(record, 15), lt(K("Status"), 3)),
            ),
            inc(
                mandate,
                Y("[Standard of Living]-[Charter Welfare]")
                + "+"
                + Y("[Standard of Living]-59")
                + "-"
                + Y("40-[Standard of Living]")
                + "-"
                + Y("[Dominant Firms]")
                + "-"
                + E("Rate", 1)
                + "*(1-"
                + E("Status", 3)
                + ")",
                100,
                gt(record, 15),
            ),
            P("Welfare", "[Standard of Living]"),
            P("Previous", "[Charter Paid]"),
            P("Dividend", 1, ai, lt(share, 45)),
            P("Dividend", 0, ai, gt(share, 75)),
        ]
    ops += cash("[Charter Paid]", True) + cash(
        "max(0,[Charter Cost]-[Charter Gross])", False
    )
    if company:
        ops.extend(
            [
                inc("Craft Fame", 1, 100, gate("Home", 4)),
                inc(trust, -1, 100, join(is_("Link", 0), lt(K("Status"), 3))),
            ]
        )
    if i != 3:
        ops.append(
            P(
                "Receipts",
                [
                    "[Charter Gross]",
                    "[Charter Gross]",
                    "[Charter Price]*[Charter Units]+max(0,[Charter Price]-2)*[Charter Local]",
                    "0",
                    "[Charter Gross]",
                    "[Charter Gross]",
                    "[Charter Gross]",
                    "[Charter Gross]-[Charter Toll]",
                ][i],
            )
        )
    ops += [
        P("Site", f"min(20,4*({source}))"),
        P(
            "Skill",
            "min(20,3*min(4,[Era number])+6*"
            + expert
            + "+4*"
            + Y("[Craft 1 Quality]-74")
            + "+2*"
            + Y("[Craft Fame]-39")
            + "+2*"
            + Y("[Charter Chapter]-1")
            + ")",
        ),
        P("Prestige", H + "*" + Y(quality)),
        P("Volume", "min(40,[Charter Volume]+[Craft Sales]+[Craft Outlet])"),
    ]
    for d in range(10, 1, -1):
        ops.append(P("Day " + str(d), V("Day " + str(d - 1))))
    ops += [
        P("Day 1", "min(4,ceil([Charter Volume]/2))"),
        P("Results", "+".join(V("Day " + str(n)) for n in range(1, 11))),
        put(score, "[Charter Base]+[Charter Site]+[Charter Results]+[Charter Skill]"),
        P("Peak", "max([Charter Peak],[Charter Reach])"),
        inc(pc, "min(2,floor([Charter Reach]/30))", 999),
        inc(
            firm + " Firm Funds",
            2,
            9999,
            join(gt(score, 49), gt(firm + " Firm Owner", 0)),
        ),
    ]
    if i == 4:
        ops.append(P("Ready", "[Charter Mode]"))
    # Repeatable domestic incidents draw from the same single event queue.
    trouble = [
        "80-[Charter Animal]",
        "[Social Unrest]",
        "[Speculation]",
        "[Charter Risk]",
        "100-[Foodstuffs Price]",
        "110-[Fuel Price]",
        "50*[External Shock]",
        "100-[Charter Union]",
    ][i]
    ops.append(P("Shock", f"max(0,{trouble})"))
    silent("Settle " + name, ops)
    rules.append(call("Settle " + name, join("<upon turn end>", civ, gt("Cities", 0))))
    if i == 0:
        action += [
            choice(
                "Order imported hides · 10 gold for 3|본국 원피 3개 구매 · 10금",
                [gain(-10), P("Pelts", "[Charter Pelts]+3"), P("Aid", 5)],
                is_("Aid", 0),
                gt("Gold", 9),
                lt("Charter Pelts", 25),
                lt("Charter Status", 3),
                gate("Market", 1),
            )
        ]
    top.insert(
        0,
        page(
            "Operating policy|산업 운영 방침",
            tip,
            action + info(("Limit", 60, 1), ("Cost", 60, 1)),
        ),
    )
    if company:
        top.insert(
            0,
            row(
                "Home sales require no foreign partner|본국 판매에는 다른 문명과의 접촉이 필요 없습니다",
                [put(pending, 0)],
            ),
        )
    top = (
        top[:3]
        + tier(score, 100)
        + top[3:]
        + [row("Close industry report|산업 보고서 닫기", [put(pending, 0)])]
    )
    event(
        "Review " + report + "|" + ko[report],
        desc
        + " Income is for the last settlement.|"
        + ko[desc]
        + " 매출과 순수입은 직전 결산 기준입니다.",
        top,
    )
