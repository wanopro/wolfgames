package com.wolfgames.app.games

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import com.wolfgames.app.ui.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import com.wolfgames.app.ui.LocalVibe
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.wolfgames.app.i18n.LocalStrings
import com.wolfgames.app.ui.BigButton
import com.wolfgames.app.ui.DieView
import com.wolfgames.app.ui.GameScaffold
import com.wolfgames.app.ui.ResultOverlay
import com.wolfgames.app.ui.SetupPanel
import com.wolfgames.app.ui.Stepper
import com.wolfgames.app.ui.WG
import kotlinx.coroutines.delay
import kotlin.random.Random

private const val BOARD = 12

private enum class SbPhase { Roll, Rolling, Pick, PickSecond, NoMove, Win }

/**
 * 1-2 숫자 뒤집기 잭팟 (1~12)
 * 주사위 2개 → 합 하나, 또는 눈 하나를 고른 뒤 나머지 눈까지 이어서 뒤집기. 뒤집을 게 없으면 다음 사람.
 * 마지막 숫자를 뒤집은 사람이 승리.
 */
@Composable
fun ShutBoxGame(onBack: () -> Unit) {
    val s = LocalStrings.current
    var players by rememberSaveable { mutableIntStateOf(2) }
    var started by rememberSaveable { mutableStateOf(false) }

    GameScaffold(s.shutTitle, onBack) {
        if (!started) {
            SetupPanel(
                description = s.shutDesc,
                onStart = { started = true },
            ) {
                Stepper(s.players, players, 1..8) { players = it }
            }
        } else {
            ShutBoxPlay(players, onSetup = { started = false })
        }
    }
}

private fun options(a: Int, b: Int, flipped: List<Boolean>): Set<Int> =
    setOf(a, b, a + b).filter { it in 1..BOARD && !flipped[it - 1] }.toSet()

@Composable
private fun ShutBoxPlay(playerCount: Int, onSetup: () -> Unit) {
    val s = LocalStrings.current
    val flipped = remember { mutableStateListOf(*Array(BOARD) { false }) }
    var turn by remember { mutableIntStateOf(0) }
    var dice by remember { mutableStateOf(listOf(1, 1)) }
    var phase by remember { mutableStateOf(SbPhase.Roll) }
    var rollKey by remember { mutableIntStateOf(0) }
    var second by remember { mutableIntStateOf(0) }
    val haptic = LocalVibe.current

    LaunchedEffect(rollKey) {
        if (rollKey == 0) return@LaunchedEffect
        repeat(10) {
            dice = listOf(Random.nextInt(1, 7), Random.nextInt(1, 7))
            delay(60)
        }
        val a = Random.nextInt(1, 7)
        val b = Random.nextInt(1, 7)
        dice = listOf(a, b)
        phase = if (options(a, b, flipped).isEmpty()) SbPhase.NoMove else SbPhase.Pick
    }

    fun nextTurn() {
        turn = (turn + 1) % playerCount
        phase = SbPhase.Roll
    }

    fun reset() {
        for (i in 0 until BOARD) flipped[i] = false
        turn = 0
        dice = listOf(1, 1)
        phase = SbPhase.Roll
    }

    /**
     * 숫자 하나 뒤집기
     * - 합을 고르면 차례 끝
     * - 주사위 눈 하나를 고르면, 나머지 눈이 아직 남아 있을 때 그것만 켜지고 이어서 고를 수 있음
     * - 두 번째 숫자까지 뒤집으면 차례 끝
     */
    fun flip(num: Int) {
        flipped[num - 1] = true
        haptic.tap()
        if (flipped.all { it }) {
            phase = SbPhase.Win
            haptic.strong()
            return
        }
        if (phase == SbPhase.PickSecond) {
            nextTurn()
            return
        }
        val a = dice[0]
        val b = dice[1]
        val isDie = num != a + b && (num == a || num == b)
        val other = if (num == a) b else a
        if (isDie && a != b && !flipped[other - 1]) {
            second = other
            phase = SbPhase.PickSecond
        } else {
            nextTurn()
        }
    }

    val avail = when (phase) {
        SbPhase.Pick -> options(dice[0], dice[1], flipped)
        SbPhase.PickSecond -> setOf(second)
        else -> emptySet()
    }
    val pColor = WG.PlayerColors[turn % WG.PlayerColors.size]

    Box(Modifier.fillMaxSize()) {
        Column(
            Modifier.fillMaxSize().padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Text(
                if (playerCount == 1) s.solo else s.turnOf(turn + 1),
                color = pColor,
                fontSize = 28.sp,
                fontWeight = FontWeight.Bold,
            )
            Text(s.numbersLeft(flipped.count { !it }), color = WG.SubText, fontSize = 14.sp)

            // 숫자 판: 남은 공간 안에 비율 유지하며 꼭 맞게 (폴드처럼 가로로 넓은 화면에서도 아래 주사위·버튼이 안 잘리게)
            Box(Modifier.weight(1f).fillMaxWidth(), contentAlignment = Alignment.TopCenter) {
            Column(Modifier.aspectRatio(1.1f), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            for (row in 0 until 3) {
                Row(Modifier.weight(1f).fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    for (col in 0 until 4) {
                        val num = row * 4 + col + 1
                        NumberTile(
                            num = num,
                            isFlipped = flipped[num - 1],
                            available = num in avail,
                            modifier = Modifier.weight(1f),
                        ) { flip(num) }
                    }
                }
            }
            }
            }

            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(16.dp),
            ) {
                DieView(dice[0], 76.dp)
                DieView(dice[1], 76.dp)
                Text("= ${dice[0] + dice[1]}", color = WG.Text, fontSize = 30.sp, fontWeight = FontWeight.Bold)
            }

            val msg = when (phase) {
                SbPhase.Roll -> s.rollPrompt
                SbPhase.Rolling -> s.rolling
                SbPhase.Pick -> s.pickPrompt(avail.sorted().joinToString(", "))
                SbPhase.PickSecond -> s.pickSecond(second)
                SbPhase.NoMove -> s.noMove
                SbPhase.Win -> ""
            }
            Text(
                msg,
                color = if (phase == SbPhase.NoMove) WG.Win else WG.Text,
                fontSize = 18.sp,
                fontWeight = FontWeight.Bold,
                textAlign = TextAlign.Center,
            )

            when (phase) {
                SbPhase.Roll -> BigButton(s.throwDice, Modifier.fillMaxWidth()) {
                    phase = SbPhase.Rolling
                    rollKey++
                }
                SbPhase.NoMove -> BigButton(s.nextPlayer, Modifier.fillMaxWidth()) { nextTurn() }
                SbPhase.PickSecond -> BigButton(
                    s.endTurn,
                    Modifier.fillMaxWidth(),
                    color = WG.Surface2,
                    contentColor = WG.Text,
                ) { nextTurn() }
                else -> Spacer(Modifier.height(56.dp))
            }
        }

        if (phase == SbPhase.Win) {
            ResultOverlay(
                title = if (playerCount == 1) s.jackpot else s.playerWins(turn + 1),
                subtitle = s.flippedLast,
                primary = s.playAgain,
                onPrimary = { reset() },
                secondary = s.changePlayers,
                onSecondary = onSetup,
            )
        }
    }
}

@Composable
private fun NumberTile(
    num: Int,
    isFlipped: Boolean,
    available: Boolean,
    modifier: Modifier,
    onClick: () -> Unit,
) {
    val bg = when {
        isFlipped -> Color(0xFF15151F)
        available -> WG.Accent
        else -> WG.Surface2
    }
    val fg = when {
        isFlipped -> Color(0xFF34344A)
        available -> Color.Black
        else -> WG.Text
    }
    Box(
        modifier
            .fillMaxHeight()
            .clip(RoundedCornerShape(14.dp))
            .background(bg)
            .clickable(enabled = available, onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        Text("$num", color = fg, fontSize = 30.sp, fontWeight = FontWeight.Black)
    }
}
