# Design decisions for a native iOS flow

## Set the scope of the screen

Write one sentence naming the person, the situation, and what they came to accomplish. For a proposed product, trace the smallest journey that delivers that outcome. For an existing app, locate what interrupts it. An optional account, a promotion, or detail that belongs after the first result can consume the entire first session. Keep a required prerequisite in the path and explain it at the point of use.

A gardener using a phone in the rain needs to record which bed was watered. One possible first release lets them choose a bed, mark it watered, and correct a mistaken entry. A seasonal chart can come later. The correction belongs in the first release because an inaccurate record undermines the next watering decision. Use this kind of consequence to decide what to keep when time is short.

Sketch a second route only if the choice is unresolved. Put actual button titles, a long record name, and an interrupted edit through it before investing in appearance. Use an existing prototype or SwiftUI preview when the unknown is interaction, layout, or available system behavior. Use a detailed mockup when several people need to agree on content or visual hierarchy. Define the specific decision the prototype will settle.

When a release is too large, keep the steps needed to finish and recover from the primary task. Compare a proposed differentiator with the time it would take to make that path dependable. In the watering example, a weekly chart can wait if saving a record currently discards the user's draft on failure. Record the concrete reason for deferral so the team can revisit it when the constraint changes.

## Establish the app’s voice

Compare two versions of one screen with the same operation and fixture data. Change one choice at a time, such as the wording of a save error or the emphasis on its recovery button. Try both during a routine action and when someone's work is at risk. A field journal might celebrate a first entry and still say plainly “Entry saved on this phone. Upload again when connected.” Check the stored entry before making that promise. Carry the chosen terms through the screen, its accessibility labels, and any notification about the same event.

## Match navigation to the content

| Relationship between screens | A suitable starting point | What to check |
| --- | --- | --- |
| One item belongs to a collection | A navigation stack with a titled detail | Open an item partway down the list, go back, then cancel a second interactive back gesture. Selection and scroll position should still make sense. |
| People frequently switch among independent destinations | Labeled tabs, each retaining its own navigation state | Switch away from a detail and back. Keep destinations stable when a section is empty and explain the empty state inside it. |
| Seeing a collection and detail together helps comparison | A split view that can collapse into one column | Resize the window with an item selected. The same item stays selected and Back reaches the collection in compact width. |
| Changing a filter, sort, or action on the current selection | A picker, menu, or toolbar scoped to the current view | Read the control label aloud. The action and the object it affects should be clear. |
| A self-contained task with a clear finish, such as creating a record | A sheet with an explicit completion and cancellation path | Determine whether people need information under the sheet to finish. If so, expose the relevant context or edit inline. Check interactive dismissal with a dirty draft. |

A sidebar can keep frequent destinations visible in a wide window. Choose the presentation using available space, including when the user resizes an iPad window. Keep a stable selection or route independent of which column presents it. Use the project's native navigation controls so back gestures, accessibility, keyboard navigation, and right-to-left transitions can follow platform behavior. [Apple’s modality guidance](https://developer.apple.com/design/human-interface-guidelines/modality)

**Interactive Back in UIKit.** In a list that clears its transient row highlight on return, coordinate the deselection with the navigation transition. If an edge swipe is cancelled, restore the highlight for the same item if it still exists. Resolve its current index path from a stable ID if the collection can change mid-transition. Keep a persistent split-view selection in the model. [Transition cancellation](https://developer.apple.com/documentation/uikit/uiviewcontrollertransitioncoordinatorcontext/iscancelled)

**Bars and disclosure.** Give peer destinations stable names and keep commands such as Export in the toolbar for the current item. Reserve a forward disclosure indicator for drilling into a hierarchy. For actions needed while typing, check whether the keyboard obscures them and consider a keyboard accessory or toolbar. Verify that Back, the primary action, and the title remain discernible as the window narrows and as content scrolls underneath them.

## Make the important content readable

- Identify the value a person looks for first, its supporting detail, and the primary action. Establish that order with type styles, alignment, and spacing before adding color. Leave enough width for real titles and enough height for wrapping.
- Use semantic roles for text, surfaces, and actions. Check custom tints on the actual surface, including sheets over dark content, high contrast, selected rows, and disabled controls. A surface that reads clearly on a mockup can disappear when elevated or placed over a photo.
- Put safe-area decisions on the element that needs them. A full-bleed image may extend under system chrome while its close button, captions, and controls stay reachable. Scroll busy content behind the bars and check legibility at both ends.
- Keep symbols aligned with neighboring text and give an ambiguous action a word label. Reinforce meaningful states with text, shape, or an icon that still distinguishes them when color is unavailable.
- On a wide screen, spend the space on a useful relationship, such as a selected plant and its watering history. At an accessibility text size the same view may need to stack. Let both decisions follow the space the content actually needs.

## Make actions predictable

Choose product language from the task. A failed upload can say “Photo saved on this device. Try uploading again.” Use that wording only if the file is actually saved. Write the visible action in the user's vocabulary, such as “Retry upload”. Match dates and measurements to the context and format them using the user's locale. A scheduled event across time zones may need a zone indicator even when a nearby reminder only needs “Tomorrow”. [Apple’s writing guidance](https://developer.apple.com/design/human-interface-guidelines/writing)

Let visible changes speak for themselves. If tapping a control starts work that finishes elsewhere, show where the result went and what happens if it fails. For a reversible edit, make recovery discoverable and restore the model. For an irreversible action, name the affected content and consequence before commitment. Motion, sound, and haptics can reinforce the result. People using silent mode or Reduce Motion still need to know what happened.

For a custom press effect, style a real button using SwiftUI’s `ButtonStyle.Configuration.isPressed` or UIKit’s control highlight state. Check touch-down, drag-out cancellation, keyboard activation and VoiceOver activation. Perform the command in the button action. If a completion banner offers Undo, make it an operable control tied to the affected record, and test that a second edit can’t make it undo the wrong record. [Button press state](https://developer.apple.com/documentation/swiftui/buttonstyleconfiguration/ispressed)

Preserve familiar system gestures. If a swipe, drag, or long press makes frequent work faster, connect it and a visible control to the same action. Check that a user can find it on the first visit, invoke it using an alternate input, and recover from a mistake. A playful effect works best when it can be missed entirely and the task still finishes. [Apple’s gesture guidance](https://developer.apple.com/design/human-interface-guidelines/gestures)

## Try the design against a real sequence

For the watering flow, start with a long bed name at a large text size, mark it watered, switch tabs, return, and undo the entry. Check the label, date, selection, and model after recovery. This tests visual hierarchy, navigation memory, and trust in the data in one sequence. Pick a sequence with equivalent stakes in the user's project.
