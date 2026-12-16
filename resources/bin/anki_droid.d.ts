/// <reference lib="dom" />
/// <reference lib="dom.iterable" />

/**
 * AnkiDroid JavaScript API.
 *
 * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API)
 */
declare class AnkiDroidJS {
  /**
   * The **`AnkiDroidJS`** constructor initializes the JavaScript bridge interface with metadata.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#api-setup)
   */
  constructor(options?: { developer?: string; version?: string });

  /**
   * The **`AnkiDroidJS.showAnswer()`** method shows the answer.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#show-answer)
   */
  showAnswer(): void;

  /**
   * The **`AnkiDroidJS.buttonAnswerEase1()`** method performs the `Again` button click.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#againhardgoodeasy)
   */
  buttonAnswerEase1(): void;

  /**
   * The **`AnkiDroidJS.buttonAnswerEase2()`** method performs the `Hard` button click.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#againhardgoodeasy)
   */
  buttonAnswerEase2(): void;

  /**
   * The **`AnkiDroidJS.buttonAnswerEase3()`** method performs the `Good` button click.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#againhardgoodeasy)
   */
  buttonAnswerEase3(): void;

  /**
   * The **`AnkiDroidJS.buttonAnswerEase4()`** method performs the `Easy` button click.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#againhardgoodeasy)
   */
  buttonAnswerEase4(): void;

  /**
   * The **`AnkiDroidJS.ankiSetCardDue()`** method sets the interval of the card to x.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#reschedule-card-with-x-days)
   */
  ankiSetCardDue(days: int): void;

  /**
   * The **`AnkiDroidJS.ankiMarkCard()`** method adds a tag called "Marked" the current note, so it can be easily found in a search.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#mark--unmark-current-card)
   */
  ankiMarkCard(): void;

  /**
   * The **`AnkiDroidJS.ankiToggleFlag()`** method adds a colored marker to the card, or toggles it off.
   * @param flag one of "none", "red", "orange", "green", "blue"
   *
   * Flags will appear during study, and can be easily found in a search.
   *
   * [AnkiDroid-Javascript-API Reference]()
   */
  ankiToggleFlag(flag: string): void;

  /**
   * The **`AnkiDroidJS.ankiBuryCard()`** method buries current card.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#bury-cards)
   */
  ankiBuryCard(): Promise<boolean>;

  /**
   * The **`AnkiDroidJS.ankiBuryCard()`** method buries current note.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#bury-notes)
   */
  ankiBuryNote(): Promise<boolean>;

  /**
   * The **`AnkiDroidJS.ankiSuspendCard()`** method suspends the current card.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#suspend-cards)
   */
  ankiSuspendCard(): Promise<boolean>;

  /**
   * The **`AnkiDroidJS.ankiSuspendNote()`** method suspends the current note.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#suspend-notes)
   */
  ankiSuspendNote(): Promise<boolean>;

  /**
   * The **`AnkiDroidJS.ankiAddTagToCard()`** method opens the tags dialog to add tags to the current note.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#open-tag-dialog)
   */
  ankiAddTagToCard(): void;

  /**
   * The **`AnkiDroidJS.ankiSetNoteTags()`** method sets or removes specific tags.
   * @param tags Tags to be set, all others are removed
   *
   * [AnkiDroid-Javascript-API Reference]()
   */
  ankiSetNoteTags(tags: string[]): void;

  /**
   * The **`AnkiDroidJS.ankiShowOptionsMenu()`** method shows the options menu.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#show-options-menu-using-javascript)
   */
  ankiShowOptionsMenu(): void;

  /**
   * The **`AnkiDroidJS.ankiShowNavDrawer()`** method shows the side navigation drawer.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#show-navigation-drawer-using-javascript)
   */
  ankiShowNavDrawer(): void;

  /**
   * The **`AnkiDroidJS.ankiShowToast()`** method shows an Android toast message.
   * @param message Message to show
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#show-toast)
   */
  ankiShowToast(message: string): void;

  /**
   * The **`AnkiDroidJS.ankiIsDisplayingAnswer()`** method gets the status whether showing the question or answer.
   * @returns **`true`** if reviewer showing answer else **`false`**
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#get-status-if-showing-question-or-answer)
   */
  ankiIsDisplayingAnswer(): boolean;

  /**
   * The **`AnkiDroidJS.ankiIsInFullscreen()`** method gets the fullscreen status.
   * @returns **`true`** if the webview has fullscreen status else **`false`**
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#get-fullscreen-status)
   */
  ankiIsInFullscreen(): boolean;

  /**
   * The **`AnkiDroidJS.ankiIsTopbarShown()`** method gets the topbar show/hidden status.
   * @returns **`true`** if the topbr is shown else **`false`**
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#get-show--hide-status-of-topbar)
   */
  ankiIsTopbarShown(): boolean;

  /**
   * The **`AnkiDroidJS.ankiIsInNightMode()`** method gets the nightmode status.
   * @returns **`true`** if in nightmode else **`false`**
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#night-mode-mode-status)
   */
  ankiIsInNightMode(): boolean;

  /**
   * The **`AnkiDroidJS.ankiIsActiveNetworkMetered()`** method gets if the connection is metered.
   * @returns **`true`** if the connection is metered else **`false`**
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#get-status-about-metered-connection)
   */
  ankiIsActiveNetworkMetered(): boolean;

  /**
   * The **`AnkiDroidJS.ankiGetNewCardCount()`** method retrieves the number of new cards available.
   * @returns number of new cards
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#new-card-count)
   */
  ankiGetNewCardCount(): Promise<int>;

  /**
   * The **`AnkiDroidJS.ankiGetLrnCardCount()`** method retrieves the number of learning cards.
   * @returns number of learn cards
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#learn-card-count)
   */
  ankiGetLrnCardCount(): Promise<int>;

  /**
   * The **`AnkiDroidJS.ankiGetRevCardCount()`** method retrieves the number of review cards due.
   * @returns number of cards to review
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#review-card-count)
   */
  ankiGetRevCardCount(): Promise<int>;

  /**
   * The **`AnkiDroidJS.ankiGetETA()`** method gets the remaining time to complete reviews.
   * @returns Remaining time to complete review
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#eta)
   */
  ankiGetETA(): Promise<int>;

  /**
   * The **`AnkiDroidJS.ankiGetCardMark()`** method checks whether the current card is marked (starred).
   * @returns **`true`** for marked, **`false`** for unmarked
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#mark-status)
   */
  ankiGetCardMark(): Promise<boolean>;

  /**
   * The **`AnkiDroidJS.ankiGetCardFlag()`** method retrieves the flag color ID associated with the card.
   * @returns int value of flag (none, red, orange, green, blue)
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#flag-status)
   */
  ankiGetCardFlag(): Promise<int>;

  /**
   * The **`AnkiDroidJS.ankiGetCardId()`** method returns the unique identifier string for the current card.
   * @returns card id
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#card-id)
   */
  ankiGetCardId(): Promise<long>;

  /**
   * The **`AnkiDroidJS.ankiGetCardNid()`** method retrieves the note ID associated with the current card.
   * @returns ID of the note which generated the card
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#notes-id)
   */
  ankiGetCardNid(): Promise<long>;

  /**
   * The **`AnkiDroidJS.ankiGetCardDid()`** method retrieves the deck ID of the current card.
   * @returns ID of the deck which contains the card
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#deck-id)
   */
  ankiGetCardDid(): Promise<long>;

  /**
   * The **`AnkiDroidJS.ankiGetDeckName()`** method returns the name of the current deck as a string.
   * @returns deck name currently showing in webview/reviewer
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#get-deck-name)
   */
  ankiGetDeckName(): Promise<string>;

  /**
   * The **`AnkiDroidJS.ankiGetCardMod()`** method gets the last modified timestamp of the card.
   * @returns the last modified time as a Unix timestamp in seconds
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#last-modified-time-of-card)
   */
  ankiGetCardMod(): Promise<long>;

  /**
   * The **`AnkiDroidJS.ankiGetCardType()`** method returns the card type
   * @returns card type (0: New, 1: Learning, 2: Review, 3: Relearning)
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#card-type)
   */
  ankiGetCardType(): Promise<int>;

  /**
   * The **`AnkiDroidJS.ankiGetCardQueue()`** method retrieves the queue position/status of the card.
   * @returns card queue (-3 = user buried, -2 = buried, -1 = suspended, 0 = new, 1=learning, 2=review, 3 = in learning, 4 = preview)
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#queue)
   */
  ankiGetCardQueue(): Promise<int>;

  /**
   * The **`AnkiDroidJS.ankiGetCardLeft()`** method returns steps/repetitions remaining for the current card.
   * @returns cf.documentation
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#card-left)
   */
  ankiGetCardLeft(): Promise<int>;

  /**
   * The **`AnkiDroidJS.ankiGetCardDue()`** method retrieves the due date/position value of the card.
   * @returns cf.documentation
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#due)
   */
  ankiGetCardDue(): Promise<long>;

  /**
   * The **`AnkiDroidJS.ankiGetCardInterval()`** method returns the current interval of the card in days.
   * @returns interval (used in SRS algorithm). Negative = seconds, positive = days.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#interval)
   */
  ankiGetCardInterval(): Promise<int>;

  /**
   * The **`AnkiDroidJS.ankiGetCardFactor()`** method retrieves the ease factor multiplier for the card.
   * @returns ease factor of the card in permille (parts per thousand)
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#card-ease-factor)
   */
  ankiGetCardFactor(): Promise<number>;

  /**
   * The **`AnkiDroidJS.ankiGetCardReps()`** method retrieves total review repetitions for the card.
   * @returns the number of reviews made on current card
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#review)
   */
  ankiGetCardReps(): Promise<int>;

  /**
   * The **`AnkiDroidJS.ankiGetCardLapses()`** method retrieves total lapses (failures) for the card.
   * @returns the number of times the card went from a "was answered correctly"
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#lapses)
   */
  ankiGetCardLapses(): Promise<int>;

  /**
   * The **`AnkiDroidJS.ankiGetCardODue()`** method retrieves the original due value if filtered/reassigned.
   * @returns in filtered decks, the original due date that the card had before moving to the filtered deck
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#original-due)
   */
  ankiGetCardODue(): Promise<long>;

  /**
   * The **`AnkiDroidJS.ankiGetCardODid()`** method retrieves the original deck ID if filtered.
   * @returns the ID of the home deck for the card if it is filtered, or 0 if not filtered
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#deck-id-of-home-deck-if-filtered)
   */
  ankiGetCardODid(): Promise<long>;

  /**
   * The **`AnkiDroidJS.ankiGetNextTime1()`** method retrieves the interval/time preview for button 1 (Again).
   * @returns the interval/time preview for button 1
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#get-next-time-for-review-in-webview)
   */
  ankiGetNextTime1(): Promise<string>;

  /**
   * The **`AnkiDroidJS.ankiGetNextTime2()`** method retrieves the interval/time preview for button 2 (Hard).
   * @returns the interval/time preview for button 2
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#get-next-time-for-review-in-webview)
   */
  ankiGetNextTime2(): Promise<string>;

  /**
   * The **`AnkiDroidJS.ankiGetNextTime3()`** method retrieves the interval/time preview for button 3 (Good).
   * @returns the interval/time preview for button 3
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#get-next-time-for-review-in-webview)
   */
  ankiGetNextTime3(): Promise<string>;

  /**
   * The **`AnkiDroidJS.ankiGetNextTime4()`** method retrieves the interval/time preview for button 4 (Easy).
   * @returns the interval/time preview for button 4
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#get-next-time-for-review-in-webview)
   */
  ankiGetNextTime4(): Promise<string>;

  /**
   * The **`AnkiDroidJS.ankiSearchCard()`** method opens the card browser from the reviewer to permit searching for cards.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#open-card-browser-and-search-with-query)
   */
  ankiSearchCard(): void;

  /**
   * The **`AnkiDroidJS.ankiTtsSetLanguage()`** method sets the TTS engine language/locale.
   * @param language The language code (e.g., 'en-US', 'ja-JP').
   * @returns Code indicating the support status for the locale
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#select-tts-language)
   */
  ankiTtsSetLanguage(language: string): Promise<int>;

  /**
   * The **`AnkiDroidJS.ankiTtsSpeak()`** method speaks the provided text using the AnkiDroid TTS engine.
   * @param text The text string to be spoken.
   * @param queueMode Optional queue mode (e.g., 0 for flush, 1 for add).
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#speak)
   */
  ankiTtsSpeak(text: string, queueMode?: number): Promise<int>;

  /**
   * The **`AnkiDroidJS.ankiTtsSetSpeechRate()`** method sets the TTS speech rate.
   * @param speechRate Speech rate. 1.0 is the normal speech rate, lower values slow down the speech (0.5 is half the normal speech rate), greater values accelerate it (2.0 is twice the normal speech rate).
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#set-tts-speed)
   */
  ankiTtsSetSpeechRate(speechRate: float): Promise<int>;

  /**
   * The **`AnkiDroidJS.ankiTtsSetPitch()`** method sets the TTS pitch
   * @param pitch Speech pitch. 1.0 is the normal pitch, lower values lower the tone of the synthesized voice, greater values increase it.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#set-tts-pitch)
   */
  ankiTtsSetPitch(pitch: float): Promise<int>;

  /**
   * The **`AnkiDroidJS.ankiTtsIsSpeaking()`** method checks whether the TTS engine is busy speaking.
   * @returns **`true`** if the TTS engine is speaking, else **`false`**
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#checks-whether-the-tts-engine-is-busy-speaking)
   */
  ankiTtsIsSpeaking(): Promise<boolean>;

  /**
   * The **`AnkiDroidJS.ankiTtsStop()`** method stops any ongoing TTS speech.
   * @returns -1 error, 0 success
   *
   * Interrupts the current utterance (whether played or rendered to file) and discards other utterances in the queue.
   *
   * [AnkiDroid-Javascript-API Reference](https://github.com/ankidroid/anki-android/wiki/AnkiDroid-Javascript-API#stop-speech)
   */
  ankiTtsStop(): Promise<int>;
}

