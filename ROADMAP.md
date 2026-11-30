# Local Code AI Lab — Suivi du Sprint

Architecture cible : remplacement local de Claude Desktop sur codebase multi-langages (C#, COBOL, JCL, YAFL, RCscript, Dura) avec protection stricte du lecteur `Z:`.

## Sprint 4h (Local Windows + GTX 1080)
- [ ] **Bloc 1 — Socle & Inférence** : Repo GitHub, Qdrant Docker, Ollama (`/v1` + Tool Calling), script `vram_calc.py`
- [ ] **Bloc 2 — Code RAG Hybride** : Indexation C# (Tree-sitter) + DSL/COBOL (regex) + Spec IBM dans 2 collections Qdrant
- [ ] **Bloc 3 — Serveur MCP & Sécurité** : Outils `search_code`, `search_ibm_spec`, `run_local_test` + blocage en dur de `Z:`
- [ ] **Bloc 4 — Boucle Agentique** : Client compatible MCP connecté à Ollama sur le mini-scénario Mainframe/Parseur
- [ ] **Bloc 5 — Bilan & Théorie** : Schéma Mermaid final, rétrospective et revue théorique

## Phase 2 (VM Distante)
- [ ] Migration endpoint `/v1` vers **vLLM** (`--enable-prefix-caching`) + benchmark charge concurrente
- [ ] Ajout **BGE-Reranker** + hook Git incrémental + **LiteLLM Proxy**