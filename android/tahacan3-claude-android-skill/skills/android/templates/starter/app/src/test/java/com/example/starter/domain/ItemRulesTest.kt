package com.example.starter.domain

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

/** Rules are plain Kotlin, so their tests need no emulator and no Robolectric: they run in milliseconds. */
class ItemRulesTest {
    @Test
    fun `blank title is rejected`() {
        assertEquals(TitleError.Blank, ItemRules.validateTitle(""))
        assertEquals(TitleError.Blank, ItemRules.validateTitle("   "))
    }

    @Test
    fun `title at the limit passes, one over fails`() {
        assertNull(ItemRules.validateTitle("a".repeat(ItemRules.MAX_TITLE_LENGTH)))
        assertEquals(
            TitleError.TooLong(ItemRules.MAX_TITLE_LENGTH),
            ItemRules.validateTitle("a".repeat(ItemRules.MAX_TITLE_LENGTH + 1)),
        )
    }

    @Test
    fun `surrounding spaces do not count toward the limit`() {
        assertNull(ItemRules.validateTitle("  " + "a".repeat(ItemRules.MAX_TITLE_LENGTH) + "  "))
    }
}
