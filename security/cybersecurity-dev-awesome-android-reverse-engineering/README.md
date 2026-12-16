<div align="center">
    <p align="center">
        <a href="https://wikipedia.org/wiki/Android_(operating_system)">
          <img width="25%" src="https://github.com/cybersecurity-dev/cybersecurity-dev/blob/main/assets/Android.svg" />
        </a>
    </p>

```mermaid
mindmap
  root((Android<br/>Reverse Engineering))
    Objectives
      Application comprehension
      Malware analysis
      Vulnerability assessment
      Digital forensics
      Incident response
      Compatibility research
    Artifacts
      APK
        AndroidManifest.xml
        classes.dex
        resources.arsc
        res directory
        assets directory
        META-INF
      Split APK
      Android App Bundle
      Native libraries
        ARM
        ARM64
        x86
        x86-64
      Runtime artifacts
        ODEX
        OAT
        VDEX
        ART
    Static Analysis
      Package metadata
        Permissions
        Components
        SDK versions
        Exported interfaces
        Intent filters
      DEX analysis
        Java-like decompilation
        Smali disassembly
        String analysis
        Cross-references
      Resource analysis
        XML layouts
        Strings
        Certificates
        Configuration files
      Native analysis
        ELF headers
        JNI functions
        Imports and exports
        Control-flow graph
      Tools
        JADX
        Apktool
        Smali
        Androguard
        Ghidra
        IDA
        Cutter
    Dynamic Analysis
      Controlled environment
        Emulator
        Test device
        Snapshots
        Isolated network
      Runtime observation
        Logs
        Files
        Databases
        Preferences
        Processes
      Instrumentation
        Java methods
        Native functions
        Parameters
        Return values
        Object state
      Tools
        ADB
        Frida
        Objection
        LLDB
        strace
        logcat
    Network Analysis
      HTTP and HTTPS
      DNS
      WebSockets
      Custom protocols
      Certificate configuration
      Tools
        Burp Suite
        mitmproxy
        Wireshark
        tcpdump
    Program Representations
      Call Graph
      Control-Flow Graph
      Data-Flow Graph
      Inter-component Graph
      Permission Graph
      API Dependency Graph
    Challenges
      Obfuscation
        Identifier renaming
        String encryption
        Control-flow transformation
      Packing
      Dynamic code loading
      Reflection
      Native code
      Anti-debugging
      Root detection
      Emulator detection
      Integrity checks
      Certificate pinning
    Results
      Architecture map
      Security findings
      Indicators of compromise
      Behavioral profile
      Evidence package
      Remediation report
```

# **`Awesome`** [Android](https://github.com/cybersecurity-dev/awesome-android-internals) [Reverse Engineering](https://github.com/cybersecurity-dev/awesome-reverse-engineering) [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
</div>

[![Android](https://img.shields.io/badge/Android-3DDC84?style=for-the-badge&logo=android&logoColor=white)]()
[![YouTube](https://img.shields.io/badge/YouTube-%23FF0000.svg?style=for-the-badge&logo=YouTube&logoColor=white)]()
[![Reddit](https://img.shields.io/badge/Reddit-FF4500?style=for-the-badge&logo=reddit&logoColor=white)]()

<p align="center">
    <a href="https://github.com/cybersecurity-dev/"><img height="25" src="https://github.com/cybersecurity-dev/cybersecurity-dev/blob/main/assets/github.svg" alt="GitHub"></a>
    &nbsp;
    <a href="https://www.youtube.com/@CyberThreatDefense"><img height="25" src="https://github.com/cybersecurity-dev/cybersecurity-dev/blob/main/assets/youtube.svg" alt="YouTube"></a>
    &nbsp;
    <a href="https://cyberthreatdefence.com/my_awesome_lists"><img height="20" src="https://github.com/cybersecurity-dev/cybersecurity-dev/blob/main/assets/blog.svg" alt="My Awesome Lists"></a>
    <img src="https://github.com/cybersecurity-dev/cybersecurity-dev/blob/main/assets/bar.gif">
</p>

## 📖 Contents
- [APK File Viewer/Editor](#apk-file-viewereditor)
- [Datasets](#datasets)
- [Scientific Research](#scientific-research)
- [My Other Awesome Lists](#my-other-awesome-lists)
- [Contributing](#contributing)
- [Contributors](#contributors)


## Analysing Steps

```mermaid
flowchart LR
    ARE["Android Reverse Engineering"]

    subgraph INPUT["Input Artifacts"]
        APK["APK"]
        SPLIT["Split APKs"]
        AAB["Android App Bundle"]
        DEX["DEX / ODEX / VDEX"]
        SO["Native .so Libraries"]
        IMG["System / Vendor Images"]
    end

    subgraph STATIC["Static Analysis"]
        META["Metadata Analysis"]
        JAVA["Java/Kotlin Analysis"]
        BYTE["DEX and Smali Analysis"]
        NATIVE["Native Binary Analysis"]
        RES["Resource Analysis"]
    end

    subgraph DYNAMIC["Dynamic Analysis"]
        DEBUG["Debugging"]
        HOOK["Instrumentation and Hooking"]
        TRACE["System Tracing"]
        RUNTIME["Runtime State Inspection"]
        TRAFFIC["Network Observation"]
    end

    subgraph OUTPUT["Analysis Output"]
        CALL["Call Graphs"]
        CFG["Control-Flow Graphs"]
        DFG["Data-Flow Findings"]
        IOC["Indicators of Compromise"]
        VULN["Security Findings"]
        REPORT["Technical Report"]
    end

    APK --> META
    APK --> JAVA
    APK --> BYTE
    APK --> RES
    SPLIT --> META
    AAB --> META
    DEX --> BYTE
    SO --> NATIVE
    IMG --> NATIVE

    META --> AAPT["aapt2 / apkanalyzer"]
    JAVA --> JADX["JADX"]
    BYTE --> APKTOOL["Apktool"]
    BYTE --> SMALI["Smali / Baksmali"]
    NATIVE --> GHIDRA["Ghidra / IDA / Cutter"]
    RES --> APKTOOL

    DEBUG --> ADB["ADB / JDWP / LLDB"]
    HOOK --> FRIDA["Frida / Objection"]
    TRACE --> STRACE["strace / logcat"]
    RUNTIME --> MEM["Memory and object inspection"]
    TRAFFIC --> PROXY["Burp / mitmproxy / Wireshark"]

    AAPT --> CALL
    JADX --> CALL
    JADX --> CFG
    SMALI --> CFG
    GHIDRA --> CFG
    FRIDA --> DFG
    PROXY --> IOC
    CALL --> VULN
    CFG --> VULN
    DFG --> VULN
    IOC --> REPORT
    VULN --> REPORT
```

### 1. Test APK (zipfile) Integrity 

```bash
zip -T <file.apk>
```
```bash
zip -T -v <file.apk>
```
### 2. Check Signatures of APK

```bash
apksigner verify <file.apk>
```


## Tools

### Analysis Frameworks
- [MobSF](https://github.com/MobSF/Mobile-Security-Framework-MobSF) - Mobile Security Framework ([MobSF](https://opensecurity.in/)) is an automated, all-in-one mobile application (Android/iOS/Windows) pen-testing, malware analysis and security assessment framework capable of performing static and dynamic analysis.
- [MASTG](https://github.com/OWASP/mastg) - The OWASP Mobile Application Security Testing Guide (MASTG) is a comprehensive manual for mobile app security testing and reverse engineering. It describes technical processes for verifying the OWASP Mobile Security Weakness Enumeration (MASWE) weaknesses, which are in alignment with the OWASP MASVS.

### APK File Viewer/Editor
- [APK Explorer & Editor](https://github.com/apk-editor/APK-Explorer-Editor) - APK Explorer & Editor ([AEE](https://apk-editor.github.io/)), includes a set of open-source tools mainly designed to check out what's inside installed APK's, is strictly made with an aim to inspect an installed APK file.

### [Disassembler](https://en.wikipedia.org/wiki/Disassembler)

### [Decompiler](https://en.wikipedia.org/wiki/Decompiler)

### [Debugging](https://en.wikipedia.org/wiki/Debugger) Tools
- [Mitmproxy](https://github.com/mitmproxy/mitmproxy) - An interactive TLS-capable intercepting [HTTP proxy](https://www.mitmproxy.org/) for penetration testers and software developers. 

### [UNI](https://wikipedia.org/wiki/Uniform_Resource_Identifier) Tools
- [apkleaks](https://github.com/dwisiswant0/apkleaks) - Scanning APK file for URIs, endpoints & secrets.


##

### Datasets
You can access the datasets [here](https://github.com/cybersecurity-dev/awesome-malware-datasets?tab=readme-ov-file#android).

### Scientific Research
You can access the Scientific Research [here](https://github.com/cybersecurity-dev/awesome-static-android-malware-analysis-scientific-research).

### My Other Awesome Lists
You can access the my other awesome lists [here](https://cyberthreatdefence.com/my_awesome_lists)

### Contributing
[Contributions of any kind welcome, just follow the guidelines](contributing.md)!

### Contributors
[Thanks goes to these contributors](https://github.com/cybersecurity-dev/awesome-android-reverse-engineering/graphs/contributors)!

### License
[![CC0](http://mirrors.creativecommons.org/presskit/buttons/88x31/svg/cc-zero.svg)](http://creativecommons.org/publicdomain/zero/1.0)

[🔼 Back to top](#awesome-android-reverse-engineering-)
