package com.mya.assistant

import org.junit.Assert.assertEquals
import org.junit.Test

class CommandRouterTest {
    @Test fun greetingReturnsWelcome() {
        assertEquals("Namaste. MyAI is ready. How can I help?", (CommandRouter.route("hello") as AssistantCommand.Reply).message)
    }
    @Test fun youtubeLaunchIsRecognized() {
        assertEquals("com.google.android.youtube", (CommandRouter.route("open YouTube") as AssistantCommand.OpenApp).packageName)
    }
    @Test fun searchQueryIsPreserved() {
        assertEquals("weather in Kathmandu", (CommandRouter.route("search weather in Kathmandu") as AssistantCommand.SearchWeb).query)
    }
}
