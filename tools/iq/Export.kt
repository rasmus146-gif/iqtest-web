import se.klokr.engine.*
import java.io.File
import kotlin.random.Random

/**
 * Frågebanken till smakprovet på klokr.se, skapad av Klokrs egen motor. Provet är appens "Första provet"
 * ([FirstTrial]): åtta frågor, två per förmåga, första varvet lätt och andra varvet efter svaren.
 * Andra varvets typer är de som webben kan rita (OTHERS). Skriver också facit för uträkningen (prov.json).
 */
private val OTHERS = listOf(PanelFamilies.MOSAIC, NumGridGenerator.TYPE, SpatialGenerator.ODD_ONE_OUT, OrderGenerator.TYPE, LetterSeriesGenerator.TYPE)

private fun str(s: String) = "\"" + s.replace("\\", "\\\\").replace("\"", "\\\"") + "\""
private fun <T> arr(l: Iterable<T>, f: (T) -> String) = l.joinToString(",", "[", "]") { f(it) }
private fun fig(f: Figure?) = f?.let { "[${it.kind.ordinal},${it.count},${it.fill.ordinal},${it.size},${it.rotation},${it.inner?.ordinal ?: -1},${it.position}]" } ?: "0"
private fun poly(p: Polyomino) = arr(p.cells.sortedBy { it.y * 100 + it.x }) { "${it.x},${it.y}" }
private fun pan(p: Panel?) = p?.let { arr(it.v) { x -> "$x" } } ?: "0"

private fun kub(p: Polycube) = arr(p.cells.sortedWith(compareBy({ it.y }, { it.z }, { it.x }))) { "${it.x},${it.y},${it.z}" }
/** Alternativen i rotation och udda ut: platta former, eller kubfigurer i tre dimensioner (märkta med "d"). */
private fun former(o: List<Option>) = if (o[0] is Option.SolidOption) "\"d\":1,\"o\":${arr(o) { kub((it as Option.SolidOption).solid) }}" else "\"o\":${arr(o) { poly((it as Option.ShapeOption).shape) }}"

private fun text(item: Item, lang: Lang): String {
    val s = item.stem
    val (lines, prompt) = when (s) {
        is Stem.Syllogism -> (listOf(Phrasing.syllogismIntro(s.terms, lang)) + s.premises.map { Phrasing.statement(it, s.terms, lang) + "." }) to Phrasing.syllogismQuestion(lang)
        is Stem.Order -> (listOf(OrderPhrasing.intro(s.names, s.attr, lang)) + s.premises.map { OrderPhrasing.statement(it, s.names, s.attr, lang) }) to
            OrderPhrasing.question(s, lang)
        else -> error("ingen text för ${item.type}")
    }
    val opts = item.options.map { o -> if (o is Option.StatementOption) Phrasing.statement(o.statement, (s as Stem.Syllogism).terms, lang) else if (o is Option.Number) "${o.value}" else (o as Option.Word).value }
    return "{\"l\":${arr(lines, ::str)},\"p\":${str(prompt)},\"o\":${arr(opts, ::str)}}"
}

private fun json(item: Item): String {
    val o = item.options
    val body = when (val s = item.stem) {
        is Stem.Matrix -> "\"s\":${arr(s.cells, ::fig)},\"o\":${arr(o) { fig((it as Option.FigureOption).figure) }}"
        is Stem.Panels -> "\"u\":${s.skin},\"n\":${s.shape},\"s\":${arr(s.cells, ::pan)},\"o\":${arr(o) { pan((it as Option.PanelOption).panel) }}"
        is Stem.NumberSeries -> "\"s\":${arr(s.terms) { "$it" }},\"o\":${arr(o) { "${(it as Option.Number).value}" }}"
        is Stem.NumberGrid -> "\"s\":${arr(s.cells) { "$it" }},\"o\":${arr(o) { "${(it as Option.Number).value}" }}"
        is Stem.LetterSeries -> "\"s\":${arr(s.letters) { c -> c?.let { str("$it") } ?: "null" }},\"o\":${arr(o) { str("${(it as Option.Letter).value}") }}"
        is Stem.Rotation -> "\"m\":${if (s.mirror) 1 else 0},\"s\":${poly(s.shape)},${former(o)}"
        is Stem.Solid -> "\"m\":${if (s.mirror) 1 else 0},\"s\":${kub(s.solid)},${former(o)}"
        Stem.OddOneOut -> former(o)
        is Stem.Syllogism, is Stem.Order -> "\"sv\":${text(item, Lang.SV)},\"en\":${text(item, Lang.EN)}"
        else -> error("kan inte ritas: ${item.type}")
    }
    return "{\"k\":${item.correct},$body}"
}

fun main(args: Array<String>) {
    val seed0 = 20261224L
    val bank = StringBuilder()
    fun level(type: String, lv: Int, n: Int): String {
        val made = LinkedHashMap<String, String>()
        var s = seed0
        while (made.size < n && s < seed0 + n * 20) { val i = Items.create(type, lv, s++); Validator.check(i)?.let { error("${i.id}: $it") }; val j = json(i); made.putIfAbsent(j.substringAfter(","), j) }
        return "\"$lv\":[" + made.values.joinToString(",\n") + "]"
    }
    val openers = FirstTrial.ORDER.map { FirstTrial.OPENERS.getValue(it) }
    // En nivå per tråd: de översta nivåerna tar längst tid. Fröet bestämmer frågan, så ordningen spelar ingen roll.
    val jobs = openers.map { Triple(it, Items.levelFor(it, FirstTrial.START_DIFFICULTY), 24) } + OTHERS.flatMap { t -> (1..10).map { Triple(t, it, 7) } }
    val made = jobs.reversed().parallelStream().map { j -> j to level(j.first, j.second, j.third) }.toList().toMap()
    val parts = jobs.groupBy { it.first }.map { (t, js) -> "\"$t\":{" + js.joinToString(",") { made.getValue(it) } + "}" }
    val types = openers + OTHERS
    File(args[0]).writeText("{\"b\":{" + types.joinToString(",") { t -> "\"$t\":" + arr(1..10) { "${Items.priorDifficulty(t, it)}" } } + "},\n\"c\":{" +
        types.joinToString(",") { "\"$it\":${Items.guess(it)}" } + "},\n\"q\":{" + parts.joinToString(",\n") + "}}\n")

    // Facit: slumpade prov med motorns egen uträkning.
    val rnd = Random(7)
    File(args[1]).writeText(arr(1..400) {
        val rs = (0 until 8).map { i ->
            val a = FirstTrial.ORDER[i % 4]
            val type = if (i < 4) FirstTrial.OPENERS.getValue(a) else OTHERS.filter { Items.abilityOf(it) == a }.random(rnd)
            val lv = if (i < 4) Items.levelFor(type, FirstTrial.START_DIFFICULTY) else rnd.nextInt(1, 11)
            Response("$type:$lv:1:v2", 0.0, 0, rnd.nextInt(100) < 60, 1000)
        }
        val r = TestResult.of(0, 0, rs)
        val likely = FirstTrial.likely(r)
        // Målet och nivån för nästa fråga per förmåga efter första varvet, som FirstTrial.next()
        val first = rs.take(4)
        val next = FirstTrial.ORDER.map { a -> val (own, others) = first.obsSplit(a); Irt.bestDifficulty(Irt.anchored(own, others).theta) }
        "{\"r\":${arr(rs) { "[${str(it.type)},${it.itemId.split(":")[1]},${if (it.correct) 1 else 0}]" }},\"theta\":${r.theta},\"se\":${r.se}," +
            "\"lo\":${likely.first},\"hi\":${likely.last},\"ok\":${FirstTrial.hasEstimate(r)}," +
            "\"ab\":${arr(FirstTrial.ORDER) { a -> "${r.abilities.first { it.ability == a }.theta}" }},\"next\":${arr(next) { "$it" }}}"
    } + "\n")
}
