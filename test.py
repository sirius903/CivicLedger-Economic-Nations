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
    put("Charter Reach", 5)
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
    put("Charter Reach", 5)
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
    assert v("Charter Reach") == 10 and v("Private Capital") >= 2
    assert v(firm + " Firm Funds") == 82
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
