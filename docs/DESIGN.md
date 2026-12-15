# Mathkit Design

Grundlage ist das [Replicate DESIGN.md](https://getdesign.md/replicate/design-md):
»AI-Laborheft trifft Printmagazin«. Creme- und Knochenflächen, dunkle Tinte,
Mono-Felder für Code und ein heisses Orange, das nur sparsam vorkommt.

Die Tokens stehen in `mathkit/theme.py`. Diese Datei ist ihre Quelle.

## Farben

| Token | Wert | Einsatz |
|---|---|---|
| `canvas` | `#f9f7f3` | Fensterhintergrund |
| `surface-bone` | `#f3f0e8` | Kopfleiste, Badges |
| `surface-card` | `#ffffff` | Fachkarten |
| `ink` | `#202020` | Titel, Haarlinie beim Hover |
| `body` | `#3a3a3a` | Fliesstext |
| `mute` | `#646464` | Nebentext |
| `hairline` | `rgba(32,32,32,0.12)` | Kartenrand |
| `primary` | `#ea2804` | Akzent, nur für »Öffnen →« und den Fokus |
| `primary-deep` | `#c01f00` | Akzent gedrückt |

## Schrift

Die Replicate-Schriften (rb-freigeist-neue, basier-square) sind kommerziell.
Mathkit nimmt die freien Schriften, die dmatkit schon mitbringt (OFL):

| Rolle | Replicate | Mathkit |
|---|---|---|
| Display | rb-freigeist-neue 700, eng gesetzt | Bricolage Grotesque Bold |
| Text, Buttons | basier-square | Geist |
| Seitenleiste, Suche | basier-square | Bricolage Grotesque 12pt (Regular, SemiBold für Themen) |
| Code, Modulcodes | jetbrains-mono | JetBrains Mono |

Grössen: Display 56 px (−1.5 px Laufweite), Kartentitel 24 px/600,
Text 15 px, Caption 12 px.

Der 12pt-Schnitt von Bricolage ist für kleine Grössen gezeichnet und liegt unter
`mathkit/assets/fonts/` (OFL). Wie bei Replicate wird nicht über ein dickeres Gewicht
betont, sondern über Schrift, Fläche und Farbe: die aktive Seite ist eine weisse Karte,
ihre Woche orange.

## Formen

- Radien: Karten `md` 10 px, Buttons `full` (Pille).
- Abstände im 4er-Raster: 8, 12, 16, 24, 32, 48.
- Ränder sind Haarlinien oder fehlen ganz, Schatten gibt es keine.

## Ladeanzeige

Der Thinking-Orb aus dmatkit (`kits/dmatkit/app/orb.py`, Port von
thinking-orbs, MIT). Auf der Startseite läuft er als Zustand `breathing`,
beim Laden eines Kits als `composing`.
