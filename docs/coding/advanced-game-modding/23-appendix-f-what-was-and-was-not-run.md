# Appendix F: What Was and Was Not Run


| Code | Run? | How |
| --- | --- | --- |
| Every Python listing and every Python exercise solution | Yes | Python 3.13 on Linux; outputs shown are what it printed (profiling paths shortened) |
| Lua in Chapters 9 and 14 and their solutions | Yes | Lua 5.4 through lupa 2.9, in the book’s harness |
| Java plugin loader (Chapter 6) and its solution | Yes | Java 21 (javac, jar, java) |
| Harmony, BepInEx, tModLoader and other C# listings | No | No .NET runtime or game available; follows current documentation |
| Fabric mixins (Chapter 6) | No | Needs Minecraft and the Fabric toolchain |
| UE4SS Lua (Chapter 7) | No | Needs an Unreal game with UE4SS |
| Kaitai Struct description (Chapter 2) | No | The Kaitai compiler was not available |
| GitHub Actions workflow (Chapter 13) | No | Runs only on GitHub |

Two bugs in this book’s own code were found by its own tools and are shown, with their fixes, where they were found: the TPAK reader’s unchecked UTF-8 decoding (Chapter 13) and the sandbox’s shared string metatable (Chapter 14). Facts about tools and versions were checked against official sources in December 2026.
