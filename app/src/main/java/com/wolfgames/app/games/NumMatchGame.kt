package com.wolfgames.app.games

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.withFrameMillis
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.drawIntoCanvas
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.input.pointer.PointerId
import androidx.compose.ui.input.pointer.changedToDown
import androidx.compose.ui.input.pointer.changedToUp
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.wolfgames.app.i18n.LocalStrings
import com.wolfgames.app.ui.BigButton
import com.wolfgames.app.ui.Ctx
import com.wolfgames.app.ui.GameScaffold
import com.wolfgames.app.ui.LocalVibe
import com.wolfgames.app.ui.TAU
import com.wolfgames.app.ui.Text
import com.wolfgames.app.ui.VTextButton
import com.wolfgames.app.ui.WG
import com.wolfgames.app.ui.die
import com.wolfgames.app.ui.text
import kotlinx.coroutines.delay
import kotlin.math.PI
import kotlin.math.min
import kotlin.math.sin
import kotlin.random.Random

private const val NM_HOLD = 500L
private const val NM_TAP = 300L
private const val NM_DTAP = 400L

private data class NmTouch(val pos: Offset, val start: Long, val color: Color, val value: Int, val ready: Boolean = false)
private data class NmDie(val pos: Offset, val value: Int, val color: Color)

/**
 * 1-6 🔮 숫자 맞추기 (v2.3)
 * - 매판 숫자 하나를 고르고(1~6 또는 🎲 랜덤) 가운데 크게 표시
 * - 각자 손가락을 0.5초 꾹 눌렀다 떼면 주사위 — 그 숫자가 나온 사람이 당첨 💀
 * - 두 번 톡톡 = 당첨자 있으면 새 숫자로 다음 판, 없으면 같은 숫자로 이어서 / 위 🔄 버튼 = 언제든 새 숫자
 * - 🎲 랜덤: 위에 큰 주사위가 숫자를 바꾸며 돌고 아래 칸도 크게 반짝, 멈추면 세 번 깜빡이고 결정
 */
@Composable
fun NumMatchGame(onBack: () -> Unit) {
    val s = LocalStrings.current
    val vibe = LocalVibe.current
    val density = LocalDensity.current
    val active = remember { mutableStateMapOf<PointerId, NmTouch>() }
    val placed = remember { mutableStateListOf<NmDie>() }
    var target by remember { mutableIntStateOf(0) }
    var pickedAt by remember { mutableLongStateOf(0L) }
    var now by remember { mutableLongStateOf(System.currentTimeMillis()) }
    var lastTapT by remember { mutableLongStateOf(0L) }
    var lastTapPos by remember { mutableStateOf(Offset.Zero) }
    var spin by remember { mutableIntStateOf(0) } // 🎲 랜덤 중 반짝이는 칸 (0 = 안 돌림)
    var spinning by remember { mutableStateOf(false) }
    val circleR = with(density) { 50.dp.toPx() }
    val ringW = with(density) { 6.dp.toPx() }
    val dTapDist = with(density) { 60.dp.toPx() }

    fun choose(v: Int) { target = v; pickedAt = System.currentTimeMillis(); placed.clear(); vibe.strong() }
    fun newRound() { placed.clear(); active.clear(); target = 0; spin = 0 }
    fun pickColor(): Color {
        val used = active.values.map { it.color } + placed.map { it.color }
        return WG.PlayerColors.firstOrNull { it !in used } ?: WG.PlayerColors.random()
    }

    LaunchedEffect(Unit) {
        while (true) {
            withFrameMillis { }
            val t = System.currentTimeMillis(); now = t
            var buzz = false
            for ((id, a) in active.toMap()) if (!a.ready && t - a.start >= NM_HOLD) { active[id] = a.copy(ready = true); buzz = true }
            if (buzz) vibe.strong()
        }
    }
    LaunchedEffect(spinning) {
        if (!spinning) return@LaunchedEffect
        val end = Random.nextInt(1, 7); var k = 0
        while (k < 12 + end) { spin = k % 6 + 1; vibe.tap(); delay(45L + k * 9L); k++ }
        val v = spin; delay(250)
        repeat(6) { f -> spin = if (f % 2 == 0) 0 else v; delay(110) } // 세 번 깜빡
        spin = v; vibe.strong(); delay(200); spinning = false; choose(v); spin = 0
    }

    GameScaffold(title = s.nmTitle, onBack = onBack, actions = { VTextButton(onClick = { newRound() }) { Text(s.nmNew, color = WG.Accent) } }) {
        Box(
            Modifier.fillMaxSize().pointerInput(Unit) {
                awaitPointerEventScope {
                    while (true) {
                        val event = awaitPointerEvent(); val t = System.currentTimeMillis()
                        for (change in event.changes) {
                            val id = change.id
                            when {
                                change.changedToDown() -> if (target != 0) { vibe.tap(); active[id] = NmTouch(change.position, t, pickColor(), Random.nextInt(1, 7)) }
                                change.changedToUp() -> {
                                    val a = active.remove(id)
                                    if (a != null) {
                                        val held = t - a.start
                                        if (held >= NM_HOLD) { placed.add(NmDie(a.pos, a.value, a.color)); if (a.value == target) vibe.strong() }
                                        else if (held < NM_TAP) {
                                            if (t - lastTapT < NM_DTAP && (a.pos - lastTapPos).getDistance() < dTapDist) { lastTapT = 0L; if (placed.any { it.value == target }) newRound() else { placed.clear(); pickedAt = t }; vibe.strong() }
                                            else { lastTapT = t; lastTapPos = a.pos }
                                        }
                                    }
                                }
                                change.pressed -> { val a = active[id]; if (a != null && a.pos != change.position) active[id] = a.copy(pos = change.position) }
                            }
                            change.consume()
                        }
                    }
                }
            },
        ) {
            Canvas(Modifier.fillMaxSize()) {
                val dn = density.density
                drawIntoCanvas { cc ->
                    val x = Ctx(cc.nativeCanvas, dn)
                    val W = size.width / dn; val H = size.height / dn
                    val tt = (now % 1_000_000L) / 1000f
                    if (target != 0) {
                        // 가운데 큰 숫자 (뽑을 때 톡 커졌다 작아짐)
                        val k = min(1f, (now - pickedAt) / 350f); val pop = 1 + sin(k * PI.toFloat()) * 0.25f
                        val s0 = min(W, H) * 0.42f * pop; val hits = placed.count { it.value == target }
                        x.save(); x.globalAlpha = if (hits > 0) 0.5f + sin(tt * 8) * 0.15f else 0.32f
                        x.translate(W / 2, H / 2 - 10); x.die(0f, 0f, s0, target, if (hits > 0) "#FF3D5A" else "#FFD740"); x.restore()
                        x.globalAlpha = 0.85f; x.text("🎯 $target", W / 2, H / 2 - 10 - s0 * 0.5f - s0 * 0.16f, s0 * 0.22f, if (hits > 0) "#FF3D5A" else "#FFD740"); x.globalAlpha = 1f
                    }
                    for (d in placed) {
                        val px = d.pos.x / dn; val py = d.pos.y / dn; val hit = d.value == target
                        val hex = String.format("#%06X", 0xFFFFFF and d.color.toArgb())
                        x.save()
                        if (hit) { x.beginPath(); x.arc(px, py, 86f, 0f, TAU); x.radialFill(px, py, 20f, 86f, listOf(0f to "rgba(255,61,90,.8)", 1f to "rgba(255,61,90,0)")); x.fill() }
                        x.globalAlpha = if (hit) 1f else 0.75f
                        x.beginPath(); x.arc(px, py, 47.5f, 0f, TAU); x.fillStyle = hex + "38"; x.fill()
                        x.translate(px, py); val sc = if (hit) 1.25f * (1 + sin(tt * 6) * 0.05f) else 0.95f; x.scale(sc, sc)
                        if (hit) x.rotate(sin(tt * 9) * 0.1f)
                        x.die(0f, 0f, 64f, d.value, if (hit) "#FF3D5A" else hex)
                        x.restore()
                        if (hit) {
                            x.font(16f); val w = x.measureText(s.nmHit) + 22
                            x.fillStyle = "#FF3D5A"; x.beginPath(); x.roundRect(px - w / 2, py + 52, w, 28f, 14f); x.fill()
                            x.text(s.nmHit, px, py + 66, 16f, "#fff")
                        }
                    }
                    x.finish()
                }
                for (a in active.values) {
                    val p = ((now - a.start).toFloat() / NM_HOLD).coerceIn(0f, 1f)
                    drawCircle(a.color, radius = circleR, center = a.pos)
                    val ringR = circleR + ringW * 1.6f
                    drawArc(if (a.ready) Color.White else a.color.copy(alpha = 0.9f), -90f, 360f * p, false, Offset(a.pos.x - ringR, a.pos.y - ringR), Size(ringR * 2f, ringR * 2f), style = Stroke(ringW, cap = StrokeCap.Round))
                    if (a.ready) drawCircle(Color.White.copy(alpha = 0.35f), radius = circleR * 0.55f, center = a.pos)
                }
            }
            if (target != 0) {
                Text(if (placed.isEmpty()) s.nmHint else if (placed.any { it.value == target }) s.nmAgain else s.nmCont, color = WG.SubText, fontSize = 16.sp, lineHeight = 24.sp, textAlign = TextAlign.Center,
                    modifier = Modifier.align(Alignment.BottomCenter).padding(start = 24.dp, end = 24.dp, bottom = 22.dp))
            } else {
                // 숫자 고르기
                Column(Modifier.fillMaxSize().background(Color(0xEB0E101A)).padding(20.dp), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(18.dp, Alignment.CenterVertically)) {
                    Text(s.nmPick, color = WG.Accent, fontSize = 22.sp, fontWeight = FontWeight.Black)
                    if (spinning) {
                        // 돌아가는 큰 주사위 (위)
                        Box(Modifier.size(132.dp), contentAlignment = Alignment.Center) {
                            if (spin != 0) Canvas(Modifier.size(120.dp)) {
                                drawCircle(Color(0x66FFD740), radius = size.minDimension * 0.62f)
                                drawIntoCanvas { cc -> val x = Ctx(cc.nativeCanvas, density.density); val sz = size.width / density.density; x.die(sz / 2, sz / 2, sz, spin); x.finish() }
                            }
                        }
                    }
                    for (row in 0..1) {
                        Row(horizontalArrangement = Arrangement.spacedBy(14.dp)) {
                            for (c in 1..3) {
                                val v = row * 3 + c; val on = spin == v
                                Box(Modifier.size(90.dp).alpha(if (spinning && !on) 0.35f else 1f).clip(RoundedCornerShape(18.dp)).background(if (on) Color(0x8CFFD740) else Color.Transparent)
                                    .then(if (on) Modifier.border(4.dp, Color(0xFFFFD740), RoundedCornerShape(18.dp)) else Modifier).clickable(enabled = !spinning) { choose(v) }, contentAlignment = Alignment.Center) {
                                    Canvas(Modifier.size(if (on) 88.dp else 78.dp)) {
                                        drawIntoCanvas { cc -> val x = Ctx(cc.nativeCanvas, density.density); val sz = size.width / density.density; x.die(sz / 2, sz / 2, sz, v); x.finish() }
                                    }
                                }
                            }
                        }
                    }
                    BigButton(s.nmRandom, enabled = !spinning) { spinning = true }
                }
            }
        }
    }
}
