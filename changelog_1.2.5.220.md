## Waystone 1.2.5.220 (changes since 1.2.5.212)

**English**

**Performance: lag while hovering bag items**
- The game rebuilds the tooltip of a bag item again and again while the cursor rests on it. Waystone used to redo its whole work (item data, comparison, pre-BiS line) on every rebuild. Now the first build does the work and each identical rebuild reuses its lines (also when the game calls the hook twice for one tooltip), so a resting cursor costs next to nothing. Anything that changes the result (other item, Shift, spec, gear, item data, settings) still builds the tooltip fresh, and a reused copy is never older than ten seconds.
- DPS comparison: a buff that comes and goes (mounting, aspects, your pet) no longer throws away every finished comparison and starts the simulation again. Results stay stored under the exact character setup they were measured with, so switching back answers from memory. Buff, pet and spellbook events are now checked once per quarter second instead of on every single event, and a restart waits a moment while your setup keeps changing.
- Fixed: item data arriving for any item (chat links, other add-ons) emptied the special-effect cache, so every hovered item was scanned again with a hidden tooltip. Now only that item's entry is refreshed, and an item whose data is still loading is retried at most every 1.5 seconds.
- Shapeshift and pet events only reset Waystone's data when your form or your pet actually changed.
- New: `/waystone perf` shows how many tooltips were built or reused since the last call, the average and slowest build, and the memory of Waystone and of all add-ons.
- New: `/waystone mem` shows Waystone's memory before and after a full cleanup, and how many learned items, drop sources and stored comparison results Waystone keeps. The cleanup can freeze the game for a moment.

**Raid loot (Hyjal Summit, Barrow Deeps, Onyxia's Lair)**
- All three raids were checked boss by boss against the published Method loot tables; 29 missing drops were added, and each Hyjal item was checked on Wowhead.
- Hyjal Summit: Shoulders of the First Priestess (Anara Chillwind), Kindred Bands (Sylvestris Dusksong), Great Bear's Mark and Snowdrift Bindings (Elder Minderel), Gloves of Flourishing Grace, Chaps of Faded Reverie, Ashleaf Treads, Astralthorn Dagger and Sacred Glade Talwar (Council of Thorns), Dream Prison Shackles (Nythus), and Final Bloom Spaulders, Mantle of Malignant Ascension, Wild God's Blessing, Wild God's Favor, Amalgamation Splitter and Worldspine Maul (The Wild King).
- Fixed: Legplates of Mourning drop from Kathris the Haunted, not Nythus.
- Barrow Deeps trash: class books and the new recipes (Totem of Urgency, Cloak of Earth and Sky, Elderwild Waistcord, Evergreen Shield, Greenhammer, Ironwood Blade, Lionheart Helm).
- Onyxia: Tome of Frost Ward V, Grimoire of Shadow Ward IV, Draconic for Dummies.

**Journal: see what you get in the end**
- Like the tier helms before, you can now expand more drops in the journal and see the reward:
  - All tier tokens (helm, shoulders, chest, boots) list every class and spec piece, e.g. "Druid · Feral · Bear", with the set quest and where to turn it in (Loren Ravenlock, Mount Hyjal).
  - Head of Onyxia: the three quest rewards to choose from.
  - Corrupted shards (Barrow Deeps): Corrupted Gemstone and Brooch of the Wardens, with the quest, the materials and what the brooch opens.
  - Mature Black Dragon Sinew (hunters): Rhok'delar and Lok'delar, with a note that the chain starts in Molten Core, which is not open in Forever yet.
  - Recipes and schematics: the item they create and the profession skill needed.

**New: pre-BiS marks**
- Bags: items on your pre-BiS lists or your gear path get a small crest in the top left corner of the slot: navy with a gold star for BiS, purple with the alternative rank, bronze with S1/S2 for the gear path step.
- Loot roll window: one line under the item name, e.g. "Pre-BiS: [Alt 2] WoW Forever +2 [Step 2] Gear path", so you know what to roll before you hover.
- Dungeon journal: the best rank (or gear path step) sits right next to the item name, with the same star and badges as the tooltip.
- Bag marks and the roll line can be switched off under Settings > Dungeon > Pre-BiS marks.

**Settings**
- Settings > Controls > "Pre-BiS line in tooltips": choose which sources (WoW Forever, Wowhead, Method, Timesaver, wowtbc) and whether the gear path appear in the tooltip line, the bag marks, the roll window and the journal.

**Tooltips**
- Items from your gear path now show it in the pre-BiS line, together with the source of that gear path, e.g. "Pre-BiS: [Step 1] Gear path · Wowhead" for a Dungeon Set 1 piece or "[Alt 2] Wowhead | [Step 2] Gear path · Wowhead" for a Tier 0.5 piece. It names the tab you have open, or every source whose gear path has the item. Before, gear path pieces that no source lists said "on no list", so a dungeon drop like Beaststalker's Belt looked unimportant although it is the first step on your path.

**Performance**
- Bag marks: refreshing a full bag is about three times faster and creates about 140 times less temporary data. Pre-BiS answers are now kept per item until your spec, open tab, faction, build variant, source settings or language change.
- Combat: buffs and debuffs on your character no longer trigger a character check each time during combat; it runs once when combat ends.

**Deutsch**

**Leistung: Ruckler beim Drüberfahren über Taschen-Items**
- Das Spiel baut den Tooltip eines Taschen-Items immer wieder neu auf, solange der Mauszeiger darauf liegt. Waystone hat dabei jedes Mal seine ganze Arbeit wiederholt (Itemdaten, Vergleich, Pre-BiS-Zeile). Jetzt erledigt der erste Aufbau die Arbeit, jeder gleiche Neuaufbau übernimmt dessen Zeilen (auch wenn das Spiel den Hook zweimal pro Tooltip aufruft). Ein ruhender Mauszeiger kostet damit fast nichts mehr. Alles, was das Ergebnis ändert (anderes Item, Shift, Spezialisierung, Ausrüstung, Itemdaten, Einstellungen), baut den Tooltip weiter neu auf, und eine übernommene Kopie ist nie älter als zehn Sekunden.
- DPS-Vergleich: Ein Buff, der kommt und geht (Aufsitzen, Aspekte, dein Begleiter), verwirft nicht mehr alle fertigen Vergleiche und startet die Simulation nicht mehr neu. Ergebnisse bleiben unter genau dem Charakter-Stand gespeichert, mit dem sie gemessen wurden. Wechselst du zurück, kommt die Antwort aus dem Speicher. Buff-, Begleiter- und Zauberbuch-Ereignisse werden jetzt einmal pro Viertelsekunde geprüft statt bei jedem einzelnen Ereignis, und ein Neustart wartet kurz, solange sich dein Stand weiter ändert.
- Behoben: Kamen Itemdaten für irgendein Item an (Chat-Links, andere Addons), wurde der Speicher für Spezialeffekte geleert, und jedes Item unter dem Mauszeiger wurde erneut mit einem versteckten Tooltip gelesen. Jetzt wird nur der Eintrag dieses Items erneuert, und ein Item, dessen Daten noch laden, wird höchstens alle 1,5 Sekunden erneut geprüft.
- Gestaltwandel- und Begleiter-Ereignisse setzen Waystones Daten nur noch zurück, wenn sich deine Gestalt oder dein Begleiter wirklich geändert hat.
- Neu: `/waystone perf` zeigt, wie viele Tooltips seit dem letzten Aufruf neu gebaut oder übernommen wurden, den durchschnittlichen und den langsamsten Aufbau sowie den Speicher von Waystone und von allen Addons.
- Neu: `/waystone mem` zeigt Waystones Speicher vor und nach einem vollständigen Aufräumen und wie viele gelernte Items, Fundorte und gespeicherte Vergleichsergebnisse Waystone hält. Das Aufräumen kann das Spiel kurz anhalten.

**Raid-Beute (Hyjalgipfel, Tiefengrabhügel, Onyxias Hort)**
- Alle drei Raids wurden Boss für Boss mit den Beutetabellen von Method abgeglichen. 29 fehlende Drops sind ergänzt, jedes Hyjal-Item wurde auf Wowhead geprüft.
- Hyjalgipfel: Shoulders of the First Priestess (Anara Chillwind), Kindred Bands (Sylvestris Dusksong), Great Bear's Mark und Snowdrift Bindings (Elder Minderel), Gloves of Flourishing Grace, Chaps of Faded Reverie, Ashleaf Treads, Astralthorn Dagger und Sacred Glade Talwar (Council of Thorns), Dream Prison Shackles (Nythus) sowie Final Bloom Spaulders, Mantle of Malignant Ascension, Wild God's Blessing, Wild God's Favor, Amalgamation Splitter und Worldspine Maul (The Wild King).
- Korrigiert: Legplates of Mourning droppt bei Kathris the Haunted, nicht bei Nythus.
- Tiefengrabhügel-Trash: Klassenbücher und die neuen Rezepte (Totem of Urgency, Cloak of Earth and Sky, Elderwild Waistcord, Evergreen Shield, Greenhammer, Ironwood Blade, Lionheart Helm).
- Onyxia: Tome of Frost Ward V, Grimoire of Shadow Ward IV, Draconic for Dummies.

**Journal: sehen, was am Ende herauskommt**
- Wie bisher bei den Set-Helmen kannst du jetzt weitere Drops im Journal aufklappen und die Belohnung sehen:
  - Alle Set-Marken (Helm, Schultern, Brust, Stiefel) zeigen jedes Klassen- und Spezialisierungs-Teil, z. B. „Druide · Wildheit · Bär“, dazu die Set-Quest und wo du sie abgibst (Loren Ravenlock, Hyjal).
  - Onyxias Kopf: die drei Questbelohnungen zur Auswahl.
  - Die fünf Splitter aus dem Tiefengrabhügel (Corrupted … Shard): Corrupted Gemstone und Brooch of the Wardens, mit Quest, Materialien und dem, was die Brosche öffnet.
  - Sehne eines ausgewachsenen schwarzen Drachen (Jäger): Rhok'delar und Lok'delar, mit dem Hinweis, dass die Kette im Geschmolzenen Kern beginnt, der in Forever noch nicht offen ist.
  - Rezepte und Baupläne: das hergestellte Item und die nötige Berufsfertigkeit.

**Neu: Pre-BiS-Symbole**
- Taschen: Items von deinen Pre-BiS-Listen oder aus deinem Stufenplan bekommen oben links im Feld ein kleines Wappen: dunkelblau mit goldenem Stern = BiS, lila mit Zahl = Alt-Rang, bronze mit S1/S2 = Schritt im Stufenplan.
- Würfelfenster: eine Zeile unter dem Item-Namen, z. B. „Pre-BiS: [Alt 2] WoW Forever +2 [Stufe 2] Stufenplan“. So weißt du schon vor dem Drüberfahren, ob du Bedarf würfeln solltest.
- Dungeon-Journal: Der beste Rang (oder die Stufenplan-Stufe) steht direkt hinter dem Item-Namen, mit demselben Stern und denselben Kästchen wie im Tooltip.
- Taschen-Symbole und die Zeile im Würfelfenster lassen sich unter Einstellungen > Dungeon > Pre-BiS-Symbole ausschalten.

**Einstellungen**
- Einstellungen > Bedienung > „Pre-BiS-Zeile im Tooltip“: Wähle, welche Quellen (WoW Forever, Wowhead, Method, Timesaver, wowtbc) und ob der Stufenplan in der Tooltip-Zeile, bei den Taschen-Symbolen, im Würfelfenster und im Journal erscheinen.

**Tooltips**
- Items aus deinem Stufenplan zeigen das jetzt in der Pre-BiS-Zeile, zusammen mit der Quelle dieses Stufenplans, z. B. „Pre-BiS: [Stufe 1] Stufenplan · Wowhead“ für ein Teil aus Dungeon-Set 1 oder „[Alt 2] Wowhead | [Stufe 2] Stufenplan · Wowhead“ für ein T0,5-Teil. Genannt wird der Reiter, den du offen hast, sonst jede Quelle, in deren Stufenplan das Item steht. Vorher stand bei Teilen aus dem Stufenplan, die keine Quelle führt, „auf keiner Liste“. Ein Dungeon-Drop wie der Bestienjägergürtel sah so unwichtig aus, obwohl er der erste Schritt in deinem Stufenplan ist.

**Leistung**
- Taschen-Symbole: Eine volle Tasche wird etwa dreimal so schnell aktualisiert und erzeugt etwa 140-mal weniger temporäre Daten. Pre-BiS-Ergebnisse werden jetzt pro Item gemerkt, bis sich Spezialisierung, offener Reiter, Fraktion, Build-Variante, Quellen-Einstellung oder Sprache ändern.
- Kampf: Buffs und Debuffs auf deinem Charakter lösen im Kampf nicht mehr jedes Mal eine Charakterprüfung aus; sie läuft einmal nach Kampfende.
