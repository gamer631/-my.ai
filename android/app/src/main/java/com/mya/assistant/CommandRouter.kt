package com.mya.assistant

sealed interface AssistantCommand {
    data class OpenApp(val packageName: String, val label: String) : AssistantCommand
    data class SearchWeb(val query: String) : AssistantCommand
    data class Reply(val message: String) : AssistantCommand
}

object CommandRouter {
    fun route(input: String): AssistantCommand {
        val text = input.trim()
        val normalized = text.lowercase()
        if (text.isBlank()) return AssistantCommand.Reply("Please say or type a command.")
        if (normalized in setOf("hello", "hi", "hey", "namaste", "नमस्ते")) {
            return AssistantCommand.Reply("Namaste. MyAI is ready. How can I help?")
        }
        val app = when {
            normalized.contains("youtube") -> "com.google.android.youtube" to "YouTube"
            normalized.contains("chrome") -> "com.android.chrome" to "Chrome"
            normalized.contains("settings") -> "com.android.settings" to "Settings"
            normalized.contains("calculator") -> "com.google.android.calculator" to "Calculator"
            else -> null
        }
        if (app != null && (normalized.startsWith("open ") || normalized.startsWith("launch ") ||
                normalized.startsWith("start ") || normalized.startsWith("खोल"))) {
            return AssistantCommand.OpenApp(app.first, app.second)
        }
        val query = when {
            normalized.startsWith("search ") -> text.substringAfter(' ').trim()
            normalized.startsWith("find ") -> text.substringAfter(' ').trim()
            normalized.startsWith("खोज ") -> text.substringAfter(' ').trim()
            else -> null
        }
        if (!query.isNullOrBlank()) return AssistantCommand.SearchWeb(query)
        return AssistantCommand.Reply(
            "I can open supported apps and search the web. Connect an AI provider in a future update for open-ended answers."
        )
    }
}
