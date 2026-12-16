<div align="center">

# 🧹📱 Clean Your Phone

### Il tuo tecnico di fiducia per lo smartphone. Ripulisci qualsiasi Android in sicurezza, con Claude Code.

**Domande → backup → analisi profonda → tabella spiegata → approvi tu → pulizia → nuova analisi → prova.**
Niente root. Niente ROM. Ogni modifica è reversibile.

[![Claude Code Skill](https://img.shields.io/badge/Claude%20Code-Skill-D97757?logo=anthropic&logoColor=white)](https://docs.claude.com/en/docs/claude-code/skills)
[![Android](https://img.shields.io/badge/Android-ADB%2C%20senza%20root-3DDC84?logo=android&logoColor=white)](#-telefoni-supportati)
[![iPhone](https://img.shields.io/badge/iPhone-revisione%20privacy%20guidata-000000?logo=apple&logoColor=white)](#-telefoni-supportati)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/Mingo07-dev/Clean_your_phone?style=social)](https://github.com/Mingo07-dev/Clean_your_phone/stargazers)

[English](README.md) · **Italiano**

</div>

---

## Perché

I telefoni arrivano con **decine di app che non hai mai chiesto**: store del produttore che installano app da soli, "magazine" sulla schermata di blocco pieni di pubblicità, servizi Facebook nascosti, telemetria, app dell'operatore. Gli strumenti di debloat esistono, ma ti mettono davanti 300 nomi incomprensibili e un pulsante "rimuovi". Una spunta sbagliata e il telefono non riceve più gli SMS.

**Clean Your Phone funziona in un altro modo.** È una skill per [Claude Code](https://claude.com/claude-code) che si comporta come un tecnico paziente seduto accanto a te:

- 🗣️ **Prima chiede.** Chi usa il telefono? Quali app contano? Banca, WhatsApp, SPID, radio FM, apparecchi acustici?
- 🔍 **Guarda tutto.** Il 100% dei pacchetti, compresi i servizi di sistema invisibili e i punti dove si nascondono i malware.
- 📋 **Spiega tutto.** Ogni app in parole semplici: cos'è, cosa fa, perché tenerla o toglierla, che rischio corri.
- ✅ **Decidi tu.** Non si rimuove nulla senza il tuo sì esplicito.
- ↩️ **Si può sempre tornare indietro.** Ogni modifica è registrata e si annulla con un comando.

Perfetta per il **telefono della mamma**, un **telefono di lavoro**, il **primo telefono di un figlio** o l'usato misteriosamente lento.

## ✨ Funzioni

| | |
|---|---|
| 🧑‍⚕️ **Intervista guidata** | Si adatta a uso lavoro, personale, anziani o bambini, così non sparisce niente di importante |
| 💾 **Backup obbligatorio** | Non va avanti finché non confermi il backup |
| 🔌 **Configurazione accompagnata** | Opzioni sviluppatore e Debug USB con i percorsi esatti per Samsung, Xiaomi, Oppo/Realme/OnePlus, Motorola, Pixel, Huawei |
| 🔬 **Analisi profonda** | Ogni pacchetto (sistema, utente, disattivato, già rimosso), chi l'ha installato, versione e data |
| 🛡️ **Controllo sicurezza** | Amministratori, servizi di accessibilità, accesso alle notifiche, sovrapposizioni, app installate fuori dal Play Store, VPN, DNS privato, app predefinite, patch di sicurezza |
| 📊 **Tabella spiegata** | Rimuovi / Tieni / Chiedi per ogni voce, con cos'è, perché e il rischio |
| 🚫 **Protezioni integrate** | Elenco di componenti intoccabili e uno script che si rifiuta di rimuoverli |
| ↩️ **Reversibile al 100%** | Solo `pm uninstall --user 0`, registro di ogni modifica, `restore.sh` per annullare una o tutte |
| 🔁 **Seconda analisi** | Trova le app che tornano da sole dopo l'accesso a Google o gli aggiornamenti |
| ✅ **Prova finale** | Chiamate, SMS, dati, fotocamera, app della banca, notifiche, pagamenti, Bluetooth |
| 🍎 **Modalità iPhone** | Rimozione guidata delle app Apple e revisione di privacy e sicurezza (senza jailbreak) |
| 🔒 **Privacy** | Le analisi restano sul tuo computer, non viene caricato nulla |

## 🚀 Avvio rapido

**Serve:** [Claude Code](https://claude.com/claude-code) (terminale o app desktop), un cavo USB dati e `adb` (la skill ti aiuta a installarlo).

### Opzione A: plugin (consigliata)

In Claude Code:

```
/plugin marketplace add Mingo07-dev/Clean_your_phone
/plugin install clean-your-phone@clean-your-phone
```

### Opzione B: manuale

```bash
git clone https://github.com/Mingo07-dev/Clean_your_phone.git
mkdir -p ~/.claude/skills
cp -r Clean_your_phone/skills/clean-your-phone ~/.claude/skills/
```

### Poi chiedi e basta

> *"Aiutami a pulire il Samsung di mia madre, è pieno di pubblicità"*
>
> *"Fai il debloat di questo Xiaomi, lo userò solo per lavoro"*
>
> *"Controlla se su questo telefono c'è qualcosa di pericoloso"*

## 🧭 Come funziona

```mermaid
flowchart LR
    A[🗣️ Domande] --> B[💾 Backup]
    B --> C[🔌 Collegamento<br/>Debug USB]
    C --> D[🔬 Analisi profonda<br/>+ sicurezza]
    D --> E[📊 Tabella spiegata<br/>Rimuovi / Tieni / Chiedi]
    E --> F{✅ Approvi}
    F -- modifiche --> E
    F -- sì --> G[🧹 Pulizia<br/>registrata e reversibile]
    G --> H[🔁 Riavvio<br/>+ nuova analisi]
    H --> I[📱 Prova finale]
    I -- qualcosa non va --> J[↩️ restore.sh]
    I -- tutto ok --> K[🔒 Disattivare<br/>Debug USB?]
```

## 📱 Telefoni supportati

| Piattaforma | Supporto |
|---|---|
| Android 7+ (qualsiasi marca) | ✅ Completo: analisi, tabella spiegata, rimozione, ripristino |
| Samsung · Xiaomi/Redmi/POCO · Oppo/Realme/OnePlus · Motorola · Pixel · Huawei/Honor | ✅ Percorsi e catalogo specifici per marca |
| iPhone | 🟡 Guidato: app Apple eliminabili, impostazioni di privacy e sicurezza (iOS non permette modifiche di sistema) |
| Computer | macOS · Linux · Windows (Git Bash o WSL) |

## 🛡️ Principi di sicurezza

1. **Nulla viene rimosso senza la tua approvazione esplicita** dell'elenco finale.
2. **Solo modifiche reversibili:** `pm uninstall --user 0` / `pm disable-user`. Mai root, sblocco del bootloader o flash.
3. **Nel dubbio si tiene.** I pacchetti sconosciuti sono segnati *Chiedi*, mai indovinati.
4. **Protezioni nel codice:** `remove.sh` rifiuta i pacchetti di sistema critici anche se finiscono nell'elenco.
5. **Privacy:** analisi e registri restano sul tuo computer.

> [!WARNING]
> Il debloat è a tuo rischio. Le app rimosse restano nella partizione di sistema e si ripristinano sempre con `restore.sh` o con un ripristino di fabbrica, ma alcuni aggiornamenti del produttore possono comportarsi in modo inatteso. Fai sempre un backup prima: la skill insiste.

## 🤝 Contribuire

Hai trovato app inutili che non sono nel catalogo? Una marca con menu diversi? **PR e issue sono benvenute**, vedi [CONTRIBUTING.md](CONTRIBUTING.md).

Se ti ha salvato (o ha salvato tua madre) dalla pubblicità sulla schermata di blocco, **lascia una ⭐**: aiuta altri a trovarla.

## 📄 Licenza

[MIT](LICENSE). Non affiliato con Google, Samsung, Xiaomi, Oppo, Realme, OnePlus, Motorola, Huawei, Apple o Anthropic.
