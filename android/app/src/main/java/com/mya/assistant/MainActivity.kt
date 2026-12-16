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
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import java.util.Locale
import java.util.concurrent.Executors

class MainActivity : ComponentActivity() {
    private var tts: TextToSpeech? = null
    private var speechRecognizer: SpeechRecognizer? = null
    private val network = Executors.newSingleThreadExecutor()
    private val preferences by lazy { getSharedPreferences("myai_settings", MODE_PRIVATE) }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        tts = TextToSpeech(this) { status ->
            if (status == TextToSpeech.SUCCESS) tts?.language = Locale.getDefault()
        }
        if (SpeechRecognizer.isRecognitionAvailable(this)) {
            speechRecognizer = SpeechRecognizer.createSpeechRecognizer(this)
        }
        setContent {
            AssistantScreen(
                startListening = ::startListening,
                speak = ::speak,
                executeLocal = ::handleCommand,
                initialServer = preferences.getString("server", "") ?: "",
                initialUsername = preferences.getString("username", "") ?: "",
                initialToken = preferences.getString("token", "") ?: "",
                authenticate = { base, username, password, create, done ->
                    network.execute {
                        try {
                            val (token, returnedName) = MyAiApi.authenticate(base, username, password, create)
                            preferences.edit().putString("server", base.trim().trimEnd('/'))
                                .putString("username", returnedName.ifBlank { username })
                                .putString("token", token).apply()
                            runOnUiThread { done(token, returnedName.ifBlank { username }, null) }
                        } catch (e: Exception) {
                            runOnUiThread { done(null, null, e.message ?: "Could not connect to MyAI server.") }
                        }
                    }
                },
                askServer = { base, token, prompt, conversationId, done ->
                    network.execute {
                        try {
                            val result = MyAiApi.chat(base, token, prompt, conversationId)
                            runOnUiThread { done(result.answer, result.conversationId, null) }
                        } catch (e: Exception) {
                            runOnUiThread { done(null, null, e.message ?: "AI server request failed.") }
                        }
                    }
                },
                loadConversations = { base, token, done ->
                    network.execute {
                        try {
                            val result = MyAiApi.loadConversations(base, token)
                            runOnUiThread { done(result, null) }
                        } catch (e: Exception) {
                            runOnUiThread { done(emptyList(), e.message ?: "Could not load history.") }
                        }
                    }
                },
                loadConversation = { base, token, id, done ->
                    network.execute {
                        try {
                            val result = MyAiApi.loadConversation(base, token, id)
                            runOnUiThread { done(result, null) }
                        } catch (e: Exception) {
                            runOnUiThread { done(emptyList(), e.message ?: "Could not load conversation.") }
                        }
                    }
                },
                logout = { base, savedToken ->
                    network.execute {
                        try { MyAiApi.logout(base, savedToken) } catch (_: Exception) { /* Local sign-out must still succeed. */ }
                        preferences.edit().remove("token").apply()
                    }
                }
            )
        }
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

    private fun speak(message: String, languageTag: String = Locale.getDefault().toLanguageTag()) {
        val locale = Locale.forLanguageTag(languageTag)
        val result = tts?.setLanguage(locale)
        if (result == TextToSpeech.LANG_MISSING_DATA || result == TextToSpeech.LANG_NOT_SUPPORTED) {
            tts?.language = Locale.getDefault()
        }
        tts?.speak(message, TextToSpeech.QUEUE_FLUSH, null, "myai-response")
    }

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
        network.shutdown()
        super.onDestroy()
    }
}

private data class ChatMessage(val speaker: String, val message: String)

@Composable
private fun AssistantScreen(
    startListening: (String, (String) -> Unit, (String) -> Unit) -> Unit,
    speak: (String, String) -> Unit,
    executeLocal: (AssistantCommand, (String) -> Unit) -> Unit,
    initialServer: String,
    initialUsername: String,
    initialToken: String,
    authenticate: (String, String, String, Boolean, (String?, String?, String?) -> Unit) -> Unit,
    askServer: (String, String, String, Int?, (String?, Int?, String?) -> Unit) -> Unit,
    loadConversations: (String, String, (List<MyAiConversation>, String?) -> Unit) -> Unit,
    loadConversation: (String, String, Int, (List<MyAiStoredMessage>, String?) -> Unit) -> Unit,
    logout: (String, String) -> Unit
) {
    val context = LocalContext.current
    var input by remember { mutableStateOf("") }
    var listening by remember { mutableStateOf(false) }
    var busy by remember { mutableStateOf(false) }
    var status by remember { mutableStateOf("SYSTEM ONLINE • READY") }
    var languageTag by remember { mutableStateOf("ne-NP") }
    var server by remember { mutableStateOf(initialServer) }
    var username by remember { mutableStateOf(initialUsername) }
    var password by remember { mutableStateOf("") }
    var token by remember { mutableStateOf(initialToken) }
    var accountName by remember { mutableStateOf(initialUsername) }
    var authError by remember { mutableStateOf("") }
    var authBusy by remember { mutableStateOf(false) }
    var conversationId by remember { mutableStateOf<Int?>(null) }
    var conversations by remember { mutableStateOf(emptyList<MyAiConversation>()) }
    var historyOpen by remember { mutableStateOf(false) }
    var historyLoading by remember { mutableStateOf(false) }
    val messages = remember { mutableStateListOf(ChatMessage("MyAI", "Namaste. I'm ready. Connect your MyAI server for full AI answers, or use local commands.")) }

    fun addReply(text: String) { messages.add(ChatMessage("MyAI", text)) }
    fun submit(text: String) {
        val prompt = text.trim()
        if (prompt.isBlank() || busy) return
        messages.add(ChatMessage("You", prompt))
        input = ""
        if (token.isNotBlank()) {
            busy = true
            status = "THINKING • CONNECTED TO MYAI"
            askServer(server, token, prompt, conversationId) { answer, returnedConversationId, error ->
                busy = false
                status = "SYSTEM ONLINE • READY"
                if (answer != null) {
                    conversationId = returnedConversationId ?: conversationId
                    addReply(answer)
                    speak(answer, languageTag)
                } else addReply("Server error: ${error ?: "Unknown error"}")
            }
        } else {
            executeLocal(CommandRouter.route(prompt)) { addReply(it) }
        }
    }

    val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (granted) {
            listening = true
            status = "LISTENING • SPEAK NOW"
            startListening(languageTag, { result ->
                listening = false; status = "SYSTEM ONLINE • READY"; submit(result)
            }, { error ->
                listening = false; status = "SYSTEM ONLINE • READY"; addReply(error)
            })
        } else {
            status = "MICROPHONE PERMISSION DENIED"
            addReply("Microphone permission is needed for voice input. You can still type commands.")
        }
    }

    Column(
        Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF07111F), Color(0xFF101B30), Color(0xFF050A12))))
            .padding(horizontal = 18.dp, vertical = 14.dp)
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text("MYAI", color = Color(0xFF67E8F9), fontSize = 13.sp, fontWeight = FontWeight.Bold, letterSpacing = 4.sp)
                Text("PERSONAL INTELLIGENCE", color = Color(0xFF91A4BD), fontSize = 10.sp, letterSpacing = 2.sp)
            }
            Text(if (token.isNotBlank()) "● AI CONNECTED" else "○ LOCAL MODE", color = if (token.isNotBlank()) Color(0xFF4ADE80) else Color(0xFFFBBF24), fontSize = 10.sp)
        }
        Spacer(Modifier.height(10.dp))
        Surface(color = Color(0xFF101F32), shape = RoundedCornerShape(14.dp)) {
            Column(Modifier.fillMaxWidth().padding(12.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
                Text("MYAI SERVER", color = Color(0xFF67E8F9), fontSize = 10.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.5.sp)
                OutlinedTextField(value = server, onValueChange = { server = it }, modifier = Modifier.fillMaxWidth(),
                    placeholder = { Text("https://your-myai-server.example") }, singleLine = true, label = { Text("Server URL") })
                if (token.isBlank()) {
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OutlinedTextField(value = username, onValueChange = { username = it }, modifier = Modifier.weight(1f),
                            label = { Text("Username") }, singleLine = true)
                        OutlinedTextField(value = password, onValueChange = { password = it }, modifier = Modifier.weight(1f),
                            label = { Text("Password") }, singleLine = true, visualTransformation = PasswordVisualTransformation())
                    }
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Button(enabled = !authBusy && server.isNotBlank() && username.length >= 3 && password.length >= 10,
                            onClick = {
                                authBusy = true; authError = ""
                                authenticate(server, username, password, false) { newToken, name, error ->
                                    authBusy = false
                                    if (newToken != null) { token = newToken; accountName = name ?: username; password = ""; authError = "" }
                                    else authError = error ?: "Sign in failed."
                                }
                            }, modifier = Modifier.weight(1f)) { Text(if (authBusy) "CONNECTING…" else "SIGN IN") }
                        OutlinedButton(enabled = !authBusy && server.isNotBlank() && username.length >= 3 && password.length >= 10,
                            onClick = {
                                authBusy = true; authError = ""
                                authenticate(server, username, password, true) { newToken, name, error ->
                                    authBusy = false
                                    if (newToken != null) { token = newToken; accountName = name ?: username; password = ""; authError = "" }
                                    else authError = error ?: "Registration failed."
                                }
                            }, modifier = Modifier.weight(1f)) { Text("CREATE ACCOUNT") }
                    }
                    if (authError.isNotBlank()) Text(authError, color = Color(0xFFFCA5A5), fontSize = 11.sp)
                    Text("Use your deployed HTTPS API URL. No API key is stored in the app.", color = Color(0xFF91A4BD), fontSize = 10.sp)
                } else {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text("Signed in as $accountName", color = Color(0xFFBBF7D0), modifier = Modifier.weight(1f), fontSize = 12.sp)
                        TextButton(onClick = {
                            val savedToken = token
                            token = ""; conversationId = null; conversations = emptyList()
                            logout(server, savedToken); addReply("Signed out. Local commands remain available.")
                        }) { Text("SIGN OUT") }
                    }
                    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        TextButton(onClick = {
                            conversationId = null
                            messages.clear()
                            addReply("New conversation started. What would you like to work on?")
                        }) { Text("＋ NEW CHAT") }
                        Box {
                            TextButton(enabled = !historyLoading, onClick = {
                                historyLoading = true
                                loadConversations(server, token) { items, error ->
                                    historyLoading = false
                                    conversations = items
                                    historyOpen = true
                                    if (error != null) addReply(error)
                                }
                            }) { Text(if (historyLoading) "LOADING…" else "CHAT HISTORY") }
                            DropdownMenu(expanded = historyOpen, onDismissRequest = { historyOpen = false }) {
                                if (conversations.isEmpty()) {
                                    DropdownMenuItem(text = { Text("No saved conversations") }, onClick = { historyOpen = false }, enabled = false)
                                } else conversations.forEach { item ->
                                    DropdownMenuItem(
                                        text = { Text(item.title.ifBlank { "Conversation ${item.id}" }, maxLines = 1) },
                                        onClick = {
                                            historyOpen = false
                                            loadConversation(server, token, item.id) { stored, error ->
                                                if (error == null) {
                                                    conversationId = item.id
                                                    messages.clear()
                                                    stored.forEach { messages.add(ChatMessage(it.role, it.content)) }
                                                } else addReply(error)
                                            }
                                        }
                                    )
                                }
                            }
                        }
                    }
                }
            }
        }
        Spacer(Modifier.height(10.dp))
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.Center, verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.size(42.dp).background(Brush.radialGradient(listOf(Color(0xFF164E63), Color(0xFF0C243B))), CircleShape), contentAlignment = Alignment.Center) {
                Text(if (listening || busy) "◉" else "✦", color = Color(0xFF67E8F9), fontSize = 25.sp)
            }
            Spacer(Modifier.width(12.dp))
            Column {
                Text(status, color = if (listening || busy) Color(0xFF67E8F9) else Color(0xFF4ADE80), fontSize = 10.sp, letterSpacing = 1.sp)
                Row {
                    TextButton(onClick = { languageTag = "ne-NP" }) { Text("नेपाली", color = if (languageTag == "ne-NP") Color(0xFF67E8F9) else Color(0xFF91A4BD)) }
                    TextButton(onClick = { languageTag = "en-US" }) { Text("ENGLISH", color = if (languageTag == "en-US") Color(0xFF67E8F9) else Color(0xFF91A4BD)) }
                }
            }
        }
        LazyColumn(Modifier.weight(1f).fillMaxWidth(), reverseLayout = true, verticalArrangement = Arrangement.spacedBy(9.dp)) {
            items(messages.asReversed()) { item ->
                Surface(color = if (item.speaker == "You") Color(0xFF12334A) else Color(0xFF172337), shape = RoundedCornerShape(16.dp)) {
                    Column(Modifier.fillMaxWidth().padding(12.dp)) {
                        Text(item.speaker.uppercase(), color = Color(0xFF67E8F9), fontSize = 10.sp, fontWeight = FontWeight.Bold)
                        Spacer(Modifier.height(4.dp))
                        Text(item.message, color = Color(0xFFE5EDF7), fontSize = 14.sp)
                    }
                }
            }
        }
        OutlinedTextField(value = input, onValueChange = { input = it }, modifier = Modifier.fillMaxWidth(),
            placeholder = { Text("Ask MyAI or type a command…", color = Color(0xFF7D8FA8)) },
            singleLine = true, shape = RoundedCornerShape(16.dp),
            colors = OutlinedTextFieldDefaults.colors(focusedTextColor = Color.White, unfocusedTextColor = Color.White,
                focusedBorderColor = Color(0xFF22D3EE), unfocusedBorderColor = Color(0xFF334155), cursorColor = Color(0xFF67E8F9)))
        Spacer(Modifier.height(8.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
            Button(onClick = { submit(input) }, enabled = input.isNotBlank() && !busy, modifier = Modifier.weight(1f),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF0E7490))) { Text(if (busy) "WAIT…" else "SEND") }
            Button(onClick = {
                if (ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
                    listening = true; status = "LISTENING • SPEAK NOW"
                    startListening(languageTag, { result ->
                        listening = false; status = "SYSTEM ONLINE • READY"; submit(result)
                    }, { error -> listening = false; status = "SYSTEM ONLINE • READY"; addReply(error) })
                } else permission.launch(Manifest.permission.RECORD_AUDIO)
            }, enabled = !busy, modifier = Modifier.weight(1f),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF164E63))) { Text(if (listening) "LISTENING…" else "🎙 VOICE") }
        }
        Spacer(Modifier.height(5.dp))
        Text("Voice input uses Android speech services. Background wake-word mode is not enabled.", color = Color(0xFF71839B), fontSize = 9.sp)
    }
}
