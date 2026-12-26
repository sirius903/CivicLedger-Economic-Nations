import jpype as j, sys, os

j.startJVM(classpath=[os.getenv("UNCIV_JAR", "Unciv.jar")], convertStrings=True)
J = j.JClass
U = lambda s: J("com.unciv." + s)
J("com.badlogic.gdx.Gdx").files = J(
    "com.badlogic.gdx.backends.headless.HeadlessFiles"
)()
app = U("UncivGame")(True)
U("UncivGame").class_.getField("Companion").get(None).setCurrent(app)
app.setSettings(U("models.metadata.GameSettings")())
cache = U("models.ruleset.RulesetCache").INSTANCE
import atexit

atexit.register(lambda: U("utils.Concurrency").INSTANCE.stopThreadPools())
print(cache.loadRulesets(True, False))
assert cache.containsKey("CivicLedger")
setup = U("models.metadata.GameSetupInfo")()
p = setup.getGameParameters()
p.getMods().add("CivicLedger")
p.setBaseRuleset("Civ V - Gods & Kings")
mod = __import__("pathlib").Path(__file__).resolve().parent.name
p.getMods().add(mod)
rs = cache.getComplexRuleset(p)
import json
from pathlib import Path

dev = Path(__file__).resolve().parent
app.getSettings().setLanguage("Korean")
tr = app.getTranslations()
tr.tryReadTranslationForCurrentLanguage()
for line in (dev / "jsons/translations/Korean.properties").read_text().splitlines():
    k, v = line.split(" = ")
    assert tr.getText(k, "Korean", p.getMods()) == v, k
app.getSettings().setLanguage("English")
val = (
    U("models.ruleset.validation.RulesetValidator")
    .class_.getField("Companion")
    .get(None)
)
err = list(val.create(rs, False).getErrorList())
print("errors", len(err))
for e in err[:20]:
    print(e.getText())
assert not err


def load(k):
    return json.loads((dev / "jsons" / f"{k}.json").read_text())


def rows(k):
    return list(rs.getEvents().get(k).getMatchingChoices(c.getState()) or [])


def alerts():
    return [a.getValue() for a in c.getPopupAlerts() if str(a.getType()) == "Event"]


def v(k):
    return c.getResourceAmount(k)


def put(k, n):
    c.addGameResource(rs.getTileResources().get(k), n - v(k))


def tick():
    city.getPopulation().setPopulation(8)
    city.getPopulation().setFoodStored(40)
    g.nextTurn(None, False)


def select(k, n=0):
    c.getPopupAlerts().clear()
    assert rows(k)[n].triggerChoice(c, None), k


for i, nat in enumerate(load("Nations")):
    name = nat["name"]
    setup = U("models.metadata.GameSetupInfo")()
    p = setup.getGameParameters()
    p.getMods().add("CivicLedger")
    p.getMods().add(mod)
    p.setBaseRuleset("Civ V - Gods & Kings")
    p.getVictoryTypes().add("Economic")
    p.setNumberOfCityStates(0)
    while p.getPlayers().size() > 2:
        p.getPlayers().pop()
    p.getPlayers()[0].setChosenCiv(name)
    p.getPlayers()[1].setChosenCiv("Rome")
    setup.getMapParameters().setSeed(820 + i)
    g = (
        U("logic.GameStarter")
        .class_.getField("Companion")
        .get(None)
        .startNewGame(setup)
    )
    app.setGameInfo(g)
    c = g.getCurrentPlayerCiv()
    assert c.getCivName() == name
    rs = g.getRuleset()
    unit = next(
        x for x in c.getUnits().getCivUnits().iterator() if x.getName() == "Settler"
    )
    city = c.addCity(unit.getTile().getPosition(), unit)
    unit.consume()
    cc = city.getCityConstructions()
    cc.addBuilding(load("Buildings")[2 * i]["name"])
    tick()
    print(
        name,
        v("Charter Reach"),
        v("Charter Settlement"),
        v("Investor Approval"),
        v("Real GDP"),
    )
    assert (
        v("Charter Settlement") == 1 and v("Charter Reach") >= 2 and v("Real GDP") > 0
    )
    assert (v("Investor Approval") > 0) == (i < 3)
    book = name + " Industry Report"
    gold = U("models.stats.Stat").Gold
    for _ in range(2):
        c.getPopupAlerts().clear()
        assert cc.purchaseConstruction(book, -1, False, gold, None) and not cc.isBuilt(
            book
        )
        assert alerts() == ["Review " + book], alerts()
        select("Review " + book, -1)
        assert not v("Charter Desk")
    c.getTech().addTechnology("Computers", False)
    put("Charter Settlement", 5)
    tick()
    print("history", alerts())
    assert len(alerts()) == 1 and alerts()[0] in [q["name"] for q in load("Events")]
    select(alerts()[0], i % 2)
    assert v("Charter Chapter") == 1 and v("National Sector") > 0
    put("Charter Interval", 0)
    put("Charter Peak", 45)
    for x in ("Trade", "Timber", "Finance", "Processed Food", "Fuel"):
        put(x + " Firm Sites", 1)
    select("Charter dispatch " + name)
    assert len(alerts()) == 1 and len(rows(alerts()[0])) == 3
    select(alerts()[0])
    assert v("Company Count") == 1 and v("Charter Chapter") == 2
    for key, value in [
        ("Available Furs", 0),
        ("Social Unrest", 45),
        ("Speculation", 55),
        ("Wartime", 1),
        ("Foodstuffs Price", 50),
        ("Fuel Price", 60),
        ("External Shock", 1),
        ("Overload", 1),
    ][i : i + 1]:
        put(key, value)
    put("Charter Peak", 45)
    select("Charter dispatch " + name)
    assert len(rows(alerts()[0])) >= 2
    select(alerts()[0], 0)
    assert v("Charter Chapter") == 3
    if v("Charter Chapter") == 3:
        select("Charter dispatch " + name)
        select(alerts()[0], -1)
    assert v("Charter Chapter") == 4
    if i < 3:
        put("Investor Approval", 10)
        select("Charter dispatch " + name)
        select(alerts()[0], -1)
        assert v("Investor Approval") == 30
    put("Wartime", 0)
    for key in [
        "Available Furs",
        "Available Cotton",
        "Available Spices",
        "Foreign Partners",
        "Available Wheat",
        "Available Oil",
        "Import Value",
        "Export Value",
    ]:
        put(key, 10)
    put("Private Capital", 0)
    firm = [
        "Timber",
        "Trade",
        "Trade",
        "Finance",
        "Processed Food",
        "Fuel",
        "Trade",
        "Timber",
    ][i]
    select("Settle " + name)
    assert (
        v("Charter Reach")
        == sum(v("Charter " + k) for k in ("Base", "Site", "Skill", "Results"))
        <= 100
    )
    assert v(firm + " Firm Funds") == 80 + 2 * int(v("Charter Reach") >= 50)

    def post():
        select("Settle " + name)
        assert 0 <= v("Charter Reach") <= 100 and v("Charter Base") <= 20

    put("Trade Exposure", 1)
    put("Trade Pause", 0)
    put("Charter Peak", 60)
    put("Political Power", 50)
    c.getPopupAlerts().clear()
    select(
        "Review " + book,
        next(
            idx
            for idx, r in enumerate(rows("Review " + book))
            if r.getText() == "Charter laws and firm"
        ),
    )
    assert alerts() == [name + " Charter laws and firm"], alerts()
    select(alerts()[0], 2)
    assert v("Charter Law") == 1 and v("Political Power") == 30
    if i == 0:
        put("Charter Law", 0)
        put("Available Furs", 1)
        put("Available Deer", 1)
        put("Charter Pelts", 0)
        put("Charter Carry", 0)
        before = c.getGold()
        post()
        print(
            "HBC",
            [
                (k, v("Charter " + k))
                for k in ("Catch", "Home", "Gross", "Paid", "Dues", "Link", "Animal")
            ],
        )
        assert (
            v("Charter Catch") >= 7
            and v("Charter Home") >= 5
            and v("Charter Dues") >= 2
        )
        assert c.getGold() - before == v("Charter Paid")
        put("Charter Mode", 4)
        post()
        assert v("Charter Animal") < 100
        put("Trade Pause", 1)
        post()
        assert not v("Charter Gross")
        put("Trade Pause", 0)
        put("Charter Status", 3)
        post()
        assert not v("Charter Home") and not v("Charter Dues")
    elif i == 1:
        put("Clothing Charter Filled", 3)
        post()
        assert v("Charter Gross") == 6 and v("Clothing Charter Order") > 0
    elif i == 2:
        c.addGold(150)
        put("Pleasure Goods Price", 75)
        post()
        assert v("Charter Holding") == 2
        put("Pleasure Goods Price", 120)
        post()
        assert not v("Charter Holding") and v("Charter Gross") > 0
    elif i == 3:
        put("Charter Deposits", 300)
        put("Credit Score", 90)
        post()
        assert v("Charter Service") > 0 and v("Charter Deposits") > 300
        put("Wartime", 1)
        post()
        assert v("Charter Reach") >= 5 and not v("Charter Flow")
    elif i == 4:
        cc.addBuilding("Food Cooperative")
        post()
        select("Settle economy")
        amount = v("Foodstuffs Charter Filled")
        print(
            "Farm deliveries",
            amount,
            v("Foodstuffs Output"),
            v("Foodstuffs Supply"),
            v("Foodstuffs Demand"),
        )
        assert amount > 0 and v("Foodstuffs Supply") >= v("Foodstuffs Demand")
        post()
        assert v("Charter Gross") == amount
    elif i == 5:
        put("Fuel Charter Filled", 6)
        put("Fuel Price", 140)
        post()
        assert v("Charter Fund") >= 7 and v("Charter Stake") > 0
    elif i == 6:
        post()
        assert (
            v("Charter Lines") == 150
            and v("Charter Staff") == 25
            and v("Charter Transit") >= 5
        )
    else:
        cc.addBuilding("Market")
        put("Craft Ports", 3)
        put("Craft Friends", 1)
        post()
        assert v("Charter Members") == 5 and v("Charter Toll") == 5
    put("Charter Peak", 100)
    put("Charter Chapter", 4)
    put("Investor Approval", 55)
    put("Civil Mandate", 55)
    put("Charter Final", 0)
    select("Charter dispatch " + name)
    assert alerts() == ["Leadership of " + name], alerts()
    select(alerts()[0], 1)
    assert v("Charter Final") == 2
    print("Network PASS", name)
    print("PASS", name)
    assert rs.getNations().get("Singapore").isCityState()
    assert not rs.getNations().get("Republic of Singapore").isCityState()
# Validate the opposite mod order as well.
p.getMods().clear()
p.getMods().add(mod)
p.getMods().add("CivicLedger")
rs = cache.getComplexRuleset(p)
assert not list(val.create(rs, False).getErrorList())
print("PASS both load orders and city state coexistence")
