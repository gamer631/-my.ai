package com.mya.assistant

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Bundle
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.speech.tts.TextToSpeech
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import java.util.Locale

class MainActivity : ComponentActivity() {
    private var tts: TextToSpeech? = null
    private var speechRecognizer: SpeechRecognizer? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        tts = TextToSpeech(this) { status ->
            if (status == TextToSpeech.SUCCESS) tts?.language = Locale.getDefault()
        }
        if (SpeechRecognizer.isRecognitionAvailable(this)) {
            speechRecognizer = SpeechRecognizer.createSpeechRecognizer(this)
        }
        setContent { AssistantScreen(::startListening, ::speak, ::handleCommand) }
    }

    private fun startListening(languageTag: String, onResult: (String) -> Unit, reportError: (String) -> Unit) {
        val recognizer = speechRecognizer ?: run {
            reportError("Speech recognition is unavailable on this device.")
            return
        }
        recognizer.setRecognitionListener(object : RecognitionListener {
            override fun onReadyForSpeech(params: Bundle?) = Unit
            override fun onBeginningOfSpeech() = Unit
            override fun onRmsChanged(rmsdB: Float) = Unit
            override fun onBufferReceived(buffer: ByteArray?) = Unit
            override fun onEndOfSpeech() = Unit
            override fun onError(error: Int) { reportError("Couldn't recognize speech (code $error). Try again or type your command.") }
            override fun onResults(results: Bundle?) {
                val result = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull()
                if (result.isNullOrBlank()) reportError("No speech detected.") else onResult(result)
            }
            override fun onPartialResults(partialResults: Bundle?) = Unit
            override fun onEvent(eventType: Int, params: Bundle?) = Unit
        })
        val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE, languageTag)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, languageTag)
            putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, false)
        }
        recognizer.startListening(intent)
    }

    private fun speak(message: String) { tts?.speak(message, TextToSpeech.QUEUE_FLUSH, null, "myai-response") }

    private fun handleCommand(command: AssistantCommand, onReply: (String) -> Unit) {
        when (command) {
            is AssistantCommand.Reply -> { onReply(command.message); speak(command.message) }
            is AssistantCommand.SearchWeb -> {
                val intent = Intent(Intent.ACTION_WEB_SEARCH).putExtra("query", command.query)
                try { startActivity(intent); onReply("Searching the web for: ${command.query}") }
                catch (_: Exception) { onReply("No browser is available to search.") }
            }
            is AssistantCommand.OpenApp -> {
                val launch = packageManager.getLaunchIntentForPackage(command.packageName)
                if (launch != null) {
                    try { startActivity(launch); onReply("Opening ${command.label}.") }
                    catch (_: Exception) { onReply("I couldn't open ${command.label}.") }
                } else onReply("${command.label} isn't installed. You can install it from the Play Store.")
            }
        }
    }

    override fun onDestroy() {
        speechRecognizer?.destroy()
        tts?.stop()
        tts?.shutdown()
        super.onDestroy()
    }
}

@Composable
private fun AssistantScreen(
    startListening: (String, (String) -> Unit, (String) -> Unit) -> Unit,
    speak: (String) -> Unit,
    execute: (AssistantCommand, (String) -> Unit) -> Unit
) {
    val context = LocalContext.current
    var input by remember { mutableStateOf("") }
    var listening by remember { mutableStateOf(false) }
    var status by remember { mutableStateOf("SYSTEM ONLINE • READY") }
    var languageTag by remember { mutableStateOf("ne-NP") }
    val messages = remember { mutableStateListOf("MyAI" to "Namaste. I'm ready. Speak or type a command.") }
    val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (granted) {
            listening = true
            status = "LISTENING • SPEAK NOW"
            startListening(languageTag, { result ->
                listening = false
                status = "SYSTEM ONLINE • READY"
                messages.add("You" to result)
                execute(CommandRouter.route(result)) { messages.add("MyAI" to it) }
            }, { error ->
                listening = false
                status = "SYSTEM ONLINE • READY"
                messages.add("MyAI" to error)
            })
        } else {
            status = "MICROPHONE PERMISSION DENIED"
            messages.add("MyAI" to "Microphone permission is needed for voice input. You can still type commands.")
        }
    }

    fun submit(text: String) {
        if (text.isBlank()) return
        messages.add("You" to text)
        execute(CommandRouter.route(text)) { messages.add("MyAI" to it) }
        input = ""
    }

    Column(
        Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF07111F), Color(0xFF101B30), Color(0xFF050A12))))
            .padding(20.dp)
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text("MYAI", color = Color(0xFF67E8F9), fontSize = 13.sp, fontWeight = FontWeight.Bold, letterSpacing = 4.sp)
                Text("PERSONAL INTELLIGENCE", color = Color(0xFF91A4BD), fontSize = 10.sp, letterSpacing = 2.sp)
            }
            Text("● SECURE SESSION", color = Color(0xFF4ADE80), fontSize = 10.sp)
        }
        Spacer(Modifier.height(28.dp))
        Box(Modifier.fillMaxWidth().weight(0.8f), contentAlignment = Alignment.Center) {
            Box(
                Modifier.size(190.dp).background(
                    Brush.radialGradient(listOf(Color(0xFF164E63), Color(0xFF0C243B), Color.Transparent)),
                    CircleShape
                ),
                contentAlignment = Alignment.Center
            ) {
                Box(Modifier.size(116.dp).background(Color(0xFF102C42), CircleShape), contentAlignment = Alignment.Center) {
                    Text(if (listening) "◉" else "✦", color = Color(0xFF67E8F9), fontSize = 52.sp)
                }
            }
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.Center, verticalAlignment = Alignment.CenterVertically) {
            TextButton(onClick = { languageTag = "ne-NP" }) { Text("नेपाली", color = if (languageTag == "ne-NP") Color(0xFF67E8F9) else Color(0xFF91A4BD)) }
            TextButton(onClick = { languageTag = "en-US" }) { Text("ENGLISH", color = if (languageTag == "en-US") Color(0xFF67E8F9) else Color(0xFF91A4BD)) }
        }
        Text(status, color = if (listening) Color(0xFF67E8F9) else Color(0xFF4ADE80), fontSize = 11.sp, letterSpacing = 1.5.sp, modifier = Modifier.align(Alignment.CenterHorizontally))
        Spacer(Modifier.height(18.dp))
        LazyColumn(Modifier.weight(1f).fillMaxWidth(), reverseLayout = true, verticalArrangement = Arrangement.spacedBy(10.dp)) {
            items(messages.asReversed()) { (speaker, message) ->
                Surface(color = if (speaker == "You") Color(0xFF12334A) else Color(0xFF172337), shape = RoundedCornerShape(16.dp)) {
                    Column(Modifier.fillMaxWidth().padding(14.dp)) {
                        Text(speaker.uppercase(), color = Color(0xFF67E8F9), fontSize = 10.sp, fontWeight = FontWeight.Bold)
                        Spacer(Modifier.height(4.dp))
                        Text(message, color = Color(0xFFE5EDF7), fontSize = 14.sp)
                    }
                }
            }
        }
        OutlinedTextField(
            value = input, onValueChange = { input = it }, modifier = Modifier.fillMaxWidth(),
            placeholder = { Text("Ask or command…", color = Color(0xFF7D8FA8)) },
            singleLine = true, shape = RoundedCornerShape(16.dp),
            colors = OutlinedTextFieldDefaults.colors(
                focusedTextColor = Color.White, unfocusedTextColor = Color.White,
                focusedBorderColor = Color(0xFF22D3EE), unfocusedBorderColor = Color(0xFF334155),
                cursorColor = Color(0xFF67E8F9)
            )
        )
        Spacer(Modifier.height(10.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
            Button(onClick = { submit(input) }, modifier = Modifier.weight(1f), colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF0E7490))) {
                Text("SEND")
            }
            Button(
                onClick = {
                    if (ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
                        listening = true
                        status = "LISTENING • SPEAK NOW"
                        startListening(languageTag, { result ->
                            listening = false; status = "SYSTEM ONLINE • READY"
                            messages.add("You" to result)
                            execute(CommandRouter.route(result)) { messages.add("MyAI" to it) }
                        }, { error -> listening = false; status = "SYSTEM ONLINE • READY"; messages.add("MyAI" to error) })
                    } else permission.launch(Manifest.permission.RECORD_AUDIO)
                },
                modifier = Modifier.weight(1f),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF164E63))
            ) { Text(if (listening) "LISTENING…" else "🎙 VOICE") }
        }
        Spacer(Modifier.height(8.dp))
        Text("Voice recognition requires an installed Android speech service. Wake-word mode is not enabled.", color = Color(0xFF71839B), fontSize = 10.sp)
    }
}
