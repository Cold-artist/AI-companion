# PERSONAL AI DESKTOP COMPANION
## Product Requirements Document (PRD)

**Project Type:** AI-Powered Desktop Application / Virtual Companion  
**Target Platform:** Windows 10 / Windows 11  
**Development Approach:** Offline-First, Modular, Local AI  
**Budget:** ₹0 — Completely Free  
**Primary Language:** Python  
**GPU:** NVIDIA GTX/RTX 3050, 6 GB VRAM  
**RAM:** 16 GB  
**Processor:** Intel Core i5, 13th Generation

**Document Status:** Initial Product Specification  
**Version:** 1.0

---

# 1. PROJECT OVERVIEW

## 1.1 Project Vision

Build a personal AI desktop companion that lives on the user's Windows desktop and is represented by a personalised 3D character.

The application must combine three primary concepts:

1. Virtual Companion.
2. Intelligent AI Assistant.
3. Desktop Awareness and Automation.

The companion should behave like a living digital character rather than a conventional chatbot.

It should be capable of understanding conversations, recognising the user's computer activities, responding to voice and text, remembering useful information, performing computer tasks and behaving independently through animations and personality.

The application must work without an internet connection.

When an internet connection is available, it should gain additional capabilities such as web searching, online research, browser interaction and accessing current information.

The internet must enhance the application, not be a requirement for its basic operation.

## 1.2 Core Objective

Create an AI companion that:

- Lives on the desktop.
- Starts automatically when Windows starts.
- Uses the user's personalised 3D character.
- Has natural movements and facial expressions.
- Communicates through voice and text.
- Understands the user's requests.
- Understands what the user is doing on the computer.
- Provides contextual assistance.
- Performs permitted computer tasks.
- Remembers previous conversations and useful information.
- Has its own personality and behavioural patterns.
- Works offline.
- Uses the internet when necessary.
- Has no subscription or recurring operating cost.

## 1.3 Product Philosophy

The application must not become just another chatbot with a character attached to it.

The character, AI intelligence, desktop awareness, animations and automation must work together as one integrated system.

The final experience should feel like having a personal digital companion living inside the computer.

---

# 2. CHARACTER DESIGN AND REFERENCE

## 2.1 Official Character Reference

The user has provided the character reference image.

**Reference image filename:**

`ai companion shubh.webp`

This image must be supplied to the AI development agent alongside this PRD.

The image is the official visual reference for the character.

Location in the project assets:

`assets/character/reference/ai companion shubh.webp`

The development agent must preserve this reference and must not independently redesign the character.

## 2.2 Character Appearance

The character must retain the following visual characteristics:

- Stylised 3D human appearance.
- Young male cartoon character.
- Wavy, medium-length dark hair.
- Black sunglasses.
- Friendly facial appearance.
- Dark black/charcoal jacket.
- Dark hoodie underneath.
- Grey sweatpants.
- Black and white sneakers.
- Similar body proportions.
- Similar facial structure.
- Similar hairstyle and overall appearance.

The character's clothing and appearance should remain consistent with the supplied reference in the initial release.

Customisation can be introduced later.

## 2.3 Character Conversion

The supplied image is a visual reference, not a completed 3D model.

The development process must:

1. Analyse the reference image.
2. Reconstruct or convert the character into a 3D model.
3. Preserve the original appearance as closely as possible.
4. Create complete 3D geometry.
5. Reconstruct hidden areas where the image does not provide sufficient information.
6. Create a suitable skeleton.
7. Rig the character.
8. Add facial controls where technically possible.
9. Prepare the model for real-time rendering.
10. Optimise it for the user's laptop.

The character must be genuinely three-dimensional.

It must support rotation, movement, walking, sitting and other animations.

A flat image with simulated 3D movement is not an acceptable final implementation.

## 2.4 Character Animation

The character must support the following animation categories.

### Basic animations
- Idle standing.
- Walking.
- Sitting.
- Sleeping.
- Waking up.
- Stretching.

### Facial expressions
- Happy.
- Sad.
- Confused.
- Surprised.
- Thinking.
- Excited.
- Neutral.
- Laughing.

### Interaction animations
- Waving.
- Looking towards the mouse.
- Looking towards the user.
- Talking.
- Listening.
- Thinking.
- Celebrating.
- Reacting to clicks.

### Activity animations
- Typing.
- Reading.
- Observing.
- Relaxing.
- Taking a break.

Animations must be smooth and must not unnecessarily consume system resources.

## 2.5 Character Behaviour

The character should not remain completely static.

It should occasionally:

- Change its standing position.
- Look around.
- Blink.
- Stretch.
- Sit down.
- Sleep.
- React to mouse movement.
- Express emotions.
- Respond to interactions.

Behaviour should be controlled by a dedicated behaviour engine.

---

# 3. DESKTOP APPLICATION

## 3.1 Desktop Integration

The companion must operate as a desktop application rather than a conventional application window.

Required functionality:

- Transparent background.
- Always-on-top support.
- Movable character.
- Resizable character.
- Mouse interaction.
- Right-click interaction menu.
- Hide and show functionality.
- Minimise to system tray.
- Automatic startup with Windows.
- Configurable screen positioning.
- Configurable character size.
- Ability to disable always-on-top behaviour.

## 3.2 Desktop Behaviour

The character should be able to:

- Stand in a desktop corner.
- Move around the screen.
- Sit near the taskbar.
- Display conversation bubbles.
- Hide when necessary.
- Appear when called.
- Move out of the way when the user needs screen space.

The character must not interfere with normal computer usage.

Mouse interaction must be implemented carefully so the character does not unnecessarily block clicks on other applications.

## 3.3 Interaction Menu

A simple interaction menu should provide access to:

- Talk.
- Type a message.
- Ask about the current screen.
- Search the internet.
- Open applications.
- View memory.
- View settings.
- Change character behaviour.
- Pause screen awareness.
- Hide the character.
- Exit the application.

## 3.4 Startup Behaviour

When Windows starts:

1. The companion launches automatically.
2. The character appears.
3. The character performs its waking-up animation.
4. It greets the user according to the configured greeting preferences.
5. Local services initialise.
6. The AI system becomes available.

Startup must not require an internet connection.

If an AI component fails to initialise, the character and basic desktop functionality should still work.

---

# 4. AI INTELLIGENCE SYSTEM

## 4.1 Central AI Brain

The application must have a central intelligence and task-routing system.

The AI brain must understand user requests and decide which subsystem should handle them.

It must coordinate:

- Local AI models.
- Online search.
- Voice processing.
- Screen understanding.
- Memory.
- Character behaviour.
- Computer automation.

The application must not consist of unrelated features that cannot communicate with one another.

## 4.2 Conversational Capabilities

The companion must support:

- Natural conversations.
- General questions.
- Technical questions.
- Programming assistance.
- Explanations.
- Problem-solving.
- Brainstorming.
- Project discussions.
- Summarisation.
- Follow-up questions.
- Context-aware responses.

It should understand previous messages in an ongoing conversation.

## 4.3 Personality

The character must have a configurable personality.

Possible personality styles:

- Friendly.
- Funny.
- Intelligent.
- Curious.
- Professional.
- Sarcastic.

Personality must influence:

- Conversation style.
- Reactions.
- Facial expressions.
- Animations.
- Greeting behaviour.
- General interactions.

The character should feel natural and should not constantly interrupt the user.

---

# 5. OFFLINE AI SYSTEM

## 5.1 Mandatory Offline Functionality

The application must remain functional without internet.

Offline functionality is a mandatory product requirement.

The following capabilities must work locally:

| Feature | Offline Support |
|---|---|
| Character rendering | Required |
| Character animations | Required |
| AI conversations | Required |
| Text interaction | Required |
| Voice recognition | Required |
| Text-to-speech | Required |
| Local memory | Required |
| Application detection | Required |
| Screen analysis | Required |
| File searching | Required |
| Computer automation | Required |
| Coding assistance | Required |
| Reminders | Required |
| Character personality | Required |

## 5.2 Local AI

Use locally installed AI models.

Ollama is the proposed model-management and inference solution.

Potential models to benchmark:

- Qwen 3 4B.
- Llama 3.2 3B.
- Gemma 3 4B.

These are candidates, not mandatory simultaneous installations.

The final selection must be based on:

- Performance.
- Memory consumption.
- Reasoning quality.
- Hardware compatibility.
- Response speed.

The system should use a lightweight model suitable for the user's hardware.

## 5.3 Hardware Constraints

Available hardware:

- 16 GB RAM.
- NVIDIA GTX/RTX 3050, 6 GB VRAM.
- Intel Core i5, 13th Generation.

The architecture must account for limited GPU memory.

Requirements:

- Avoid loading multiple unnecessarily large models simultaneously.
- Unload unused models when appropriate.
- Use CPU fallback where necessary.
- Monitor resource consumption.
- Avoid unnecessary background processes.
- Keep the desktop application responsive.
- Use lightweight models for everyday tasks.

The character should not lag because the AI is processing a request.

---

# 6. ONLINE AI CAPABILITIES

## 6.1 Online Mode

When internet is available, the companion should be capable of performing internet-dependent tasks.

Online capabilities must be integrated with the same central AI brain.

## 6.2 Web Searching

The companion should support:

- General web searches.
- Technical research.
- Job searches.
- Company research.
- Documentation searches.
- Tutorial searches.
- Product comparisons.
- Current news.
- Educational research.
- YouTube searches.

## 6.3 Browser Interaction

The companion should be able to open and interact with the user's browser.

Proposed technology: Playwright.

Expected workflow:

1. Receive the user's request.
2. Understand the requested information.
3. Open the browser when necessary.
4. Perform the search.
5. Read relevant results.
6. Collect information.
7. Summarise the information.
8. Explain the findings.
9. Provide source references.
10. Accept follow-up questions.

Example:

User: "Search for the latest Python frameworks."

Expected behaviour:

- Open browser.
- Search the internet.
- Collect relevant information.
- Read suitable sources.
- Explain the findings.
- Provide useful references.

The application must not pretend that information is current when it has not actually searched the internet.

## 6.4 Online and Offline Switching

The application must automatically determine whether a task requires internet access.

Examples:

| User request | Preferred system |
|---|---|
| Explain Python loops | Local AI |
| Explain SQL joins | Local AI |
| Open VS Code | Local automation |
| Search latest AI news | Online |
| Find current jobs | Online |
| Explain a screenshot | Local vision |
| Search latest documentation | Online |
| Remember a preference | Local memory |

When internet is unavailable, online-dependent requests must receive an honest explanation.

Offline functionality must continue normally.

---

# 7. SCREEN AWARENESS

## 7.1 Objective

The companion must understand the user's current computer activities.

It should be capable of identifying the active application and analysing screen content when appropriate.

## 7.2 Application Awareness

Recognise commonly used applications, including:

- Visual Studio Code.
- Browsers.
- Microsoft Excel.
- Microsoft Word.
- PDF readers.
- File Explorer.
- Terminal applications.
- Other commonly used desktop software.

Application detection should work without continuously capturing screenshots.

## 7.3 Screen Understanding

The companion should be capable of understanding:

- Text.
- Images.
- Error messages.
- Code.
- Tables.
- Documents.
- Browser content.
- Application interfaces.
- Diagrams.

Use local vision models wherever practical.

## 7.4 Contextual Assistance

Examples:

When coding:
- Recognise the code editor.
- Offer coding assistance.
- Help explain errors.

When using Excel:
- Offer formula assistance.
- Explain spreadsheet data.
- Help with tables.

When reading PDFs:
- Offer summaries.
- Explain difficult sections.

When browsing:
- Understand the current webpage.
- Answer questions about visible content.

When watching videos:
- Avoid unnecessary interruptions.
- Respond when the user requests assistance.

## 7.5 Screen Monitoring Controls

Mandatory controls:

- Enable or disable screen awareness.
- Pause monitoring.
- Manual screenshot analysis.
- Automatic application detection.
- Configurable analysis frequency.
- Private application exclusions.
- Visible monitoring status.

Sensitive screen content must not automatically be sent to external services.

---

# 8. VOICE INTERACTION

## 8.1 Voice Capabilities

The companion must support natural voice communication.

Required features:

- Wake-word activation.
- Voice commands.
- Speech recognition.
- Spoken AI responses.
- Adjustable speaking speed.
- Interruptible speech.
- Voice conversations.
- Text fallback.
- Configurable voice.

## 8.2 Offline Voice

Voice interaction must remain available without internet.

Potential technologies:

- Whisper for speech recognition.
- Piper or another suitable open-source engine for text-to-speech.
- A lightweight local wake-word detection solution.

Final technology choices must be benchmarked on the available hardware.

## 8.3 Voice Behaviour

When the user speaks:

1. Detect the wake word.
2. Activate listening.
3. Capture the request.
4. Convert speech into text.
5. Process the request.
6. Generate a response.
7. Speak the response.
8. Synchronise character expressions and talking animations where supported.

The user should also be able to communicate through text at any time.

---

# 9. MEMORY SYSTEM

## 9.1 Objective

The companion should retain useful information across application restarts.

Memory must be stored locally.

Proposed database: SQLite.

## 9.2 Memory Categories

### Personal Memory
- User preferences.
- Basic information.
- Preferred interaction style.

### Conversational Memory
- Previous conversations.
- Relevant context.
- Important discussions.

### Project Memory
- Project names.
- Project progress.
- Technical information.
- Ongoing work.

### Application Memory
- Frequently used applications.
- User preferences.
- Common workflows.

### Task Memory
- Pending tasks.
- Reminders.
- Previously requested actions.

## 9.3 Memory Management

Users must be able to:

- View stored information.
- Edit information.
- Delete information.
- Clear conversation history.
- Disable memory.
- Control what information is saved.

The system must not silently store unnecessary sensitive information.

---

# 10. COMPUTER AUTOMATION

## 10.1 Objective

The companion must be capable of performing permitted computer operations.

It should not simply explain how to perform every task manually.

## 10.2 Required Capabilities

- Open applications.
- Close applications.
- Search local files.
- Open folders.
- Create folders.
- Open projects.
- Type text.
- Perform permitted mouse interactions.
- Navigate websites.
- Fill forms.
- Perform repetitive tasks.
- Manage simple workflows.
- Create reminders.
- Perform calculations.

Potential technologies:

- Python.
- PyAutoGUI.
- Windows APIs.
- Playwright.

The implementation must use the most reliable method available for each operation.

## 10.3 Permission System

| Operation | Permission |
|---|---|
| Open applications | Automatic |
| Search files | Automatic |
| Read selected documents | Automatic |
| Basic calculations | Automatic |
| Type into applications | User permission where appropriate |
| Delete files | Explicit confirmation |
| Send emails | Explicit confirmation |
| Submit forms | Explicit confirmation |
| Make purchases | Explicit confirmation |

The companion must never perform potentially destructive or externally consequential actions without appropriate user confirmation.

---

# 11. CHARACTER BEHAVIOUR ENGINE

## 11.1 Objective

Create a dedicated system controlling the character's autonomous behaviour.

The character should appear alive even when the user is not actively interacting with it.

## 11.2 Behaviour

- Wake up when the application starts.
- Greet the user.
- Sleep after prolonged inactivity.
- Wake when interacted with.
- Look towards the mouse.
- Occasionally change posture.
- React to interactions.
- Celebrate task completion.
- Express emotions.
- Remind the user about breaks.
- React to relevant changes in computer activity.

## 11.3 Context-Aware Behaviour

| Situation | Expected behaviour |
|---|---|
| Laptop startup | Wake up |
| Coding | Observe and offer assistance when appropriate |
| Watching videos | Relax and avoid interruptions |
| Reading | Remain quiet |
| Long working session | Offer a break reminder |
| User interaction | Respond |
| User inactivity | Sleep |
| Task completed | Celebrate |

Autonomous interactions must be configurable.

The character should never become annoying or excessively intrusive.

---

# 12. USER INTERFACE AND EXPERIENCE

The application should have two primary interaction surfaces.

### A. Desktop Character

The character remains available on the desktop.

It provides:
- Animations.
- Expressions.
- Speech bubbles.
- Mouse interaction.
- Quick access to the assistant.

### B. Companion Control Interface

A separate lightweight interface should provide:

- Conversation history.
- Text input.
- Voice controls.
- Memory management.
- Settings.
- Character customisation.
- Screen awareness controls.
- Automation permissions.
- Model status.
- Internet connectivity status.

The interface must be clean, modern and easy to understand.

Avoid unnecessary visual complexity.

---

# 13. PRIVACY AND SECURITY

Privacy is a mandatory requirement.

The application should prioritise local processing.

Requirements:

1. Store personal memory locally.
2. Store conversations locally.
3. Do not upload screenshots automatically.
4. Provide visible screen monitoring status.
5. Allow private application exclusions.
6. Allow monitoring to be paused.
7. Ask before sensitive computer operations.
8. Do not execute arbitrary downloaded scripts.
9. Avoid unnecessary external data transmission.
10. Provide memory deletion controls.

Online research may require internet access, but local information should not automatically be transmitted as part of unrelated searches.

---

# 14. ZERO-BUDGET REQUIREMENTS

The entire application must be designed around a zero-budget requirement.

The following are prohibited:

- Paid AI APIs.
- Paid subscriptions.
- Paid cloud services.
- Paid character assets.
- Paid databases.
- Trial-based dependencies.
- Mandatory hosted infrastructure.
- Paid development software.
- Recurring usage charges.

Potential technology choices must be checked for licensing and actual usage restrictions.

## 14.1 Local-First Architecture

Core functionality must operate locally.

The application must not depend on:

- OpenAI API.
- Gemini API.
- Claude API.
- Paid cloud inference.
- Mandatory external authentication.
- Paid hosting.

Online features should use free, publicly accessible resources where possible.

The application should remain usable if an external search service changes its availability.

## 14.2 Cost Transparency

If an optional feature requires a paid service, it must not be silently introduced.

The development agent must either find a suitable free alternative or report the limitation.

No component should introduce unexpected recurring costs.

---

# 15. TECHNICAL ARCHITECTURE

## 15.1 Proposed Technology Stack

| Component | Proposed technology |
|---|---|
| Main application | Python |
| Desktop interface | PySide6 |
| 3D character modelling | Blender |
| 3D rendering | Three.js or suitable local rendering solution |
| Character animations | Blender |
| Local AI inference | Ollama |
| Language models | Qwen / suitable lightweight models |
| Speech recognition | Whisper |
| Text-to-speech | Piper / suitable alternative |
| Memory database | SQLite |
| Screen capture | Suitable Windows/Python libraries |
| Vision understanding | Local vision models |
| Computer automation | PyAutoGUI / Windows APIs |
| Browser automation | Playwright |

The technology stack is a proposed baseline, not permission to install every listed package.

The development agent must verify compatibility and select the simplest reliable implementation.

## 15.2 Modular Architecture

The project should be separated into independent modules.

### Module 1: Character Engine
Responsible for:
- Rendering.
- Animations.
- Facial expressions.
- Character interactions.
- Model management.

### Module 2: Desktop Engine
Responsible for:
- Transparent overlay.
- Window management.
- Mouse interaction.
- Startup.
- System tray.

### Module 3: AI Brain
Responsible for:
- Reasoning.
- Conversations.
- Request interpretation.
- Task routing.

### Module 4: Screen Awareness Engine
Responsible for:
- Application detection.
- Screen capture.
- Visual analysis.
- Context extraction.

### Module 5: Voice Engine
Responsible for:
- Wake-word detection.
- Speech recognition.
- Text-to-speech.
- Audio interaction.

### Module 6: Memory Engine
Responsible for:
- Persistent memory.
- Conversation history.
- Project information.
- Memory management.

### Module 7: Automation Engine
Responsible for:
- Application control.
- File operations.
- Browser interactions.
- Computer automation.

### Module 8: Behaviour Engine
Responsible for:
- Character mood.
- Autonomous behaviour.
- Reactions.
- Greetings.
- Idle animations.

### Module 9: Online Research Engine
Responsible for:
- Web searching.
- Browser interaction.
- Information collection.
- Source references.
- Research summaries.

Modules must communicate through clearly defined interfaces.

They should not depend unnecessarily on one another's internal implementation.

---

# 16. DEVELOPMENT ROADMAP

Development must be incremental.

The agent must not attempt to implement the entire application in one operation.

## PHASE 1 — PROJECT FOUNDATION

Objectives:
- Create project structure.
- Configure Python environment.
- Establish application entry point.
- Create basic desktop interface.
- Implement configuration management.
- Establish logging and error handling.

Expected result:

A working desktop application with a stable foundation.

## PHASE 2 — CHARACTER INTEGRATION

Objectives:
- Use the supplied character reference.
- Reconstruct or obtain a suitable 3D model.
- Preserve the character's appearance.
- Implement model loading.
- Establish rendering.

Expected result:

The character appears as a genuine 3D model.

## PHASE 3 — CHARACTER ANIMATIONS

Objectives:
- Implement idle animation.
- Implement walking.
- Implement sitting.
- Implement sleeping.
- Implement waking.
- Implement basic facial expressions.
- Implement talking and listening states.

Expected result:

The character moves naturally and responds visually.

## PHASE 4 — DESKTOP INTEGRATION

Objectives:
- Transparent desktop overlay.
- Always-on-top support.
- Dragging.
- Resizing.
- System tray.
- Automatic startup.
- Character visibility controls.

Expected result:

The character behaves like a proper desktop companion.

## PHASE 5 — LOCAL AI

Objectives:
- Integrate local model inference.
- Implement conversational interface.
- Implement request routing.
- Implement conversation context.
- Handle offline operation.

Expected result:

The companion can communicate intelligently without internet.

## PHASE 6 — VOICE SYSTEM

Objectives:
- Implement wake-word detection.
- Implement speech recognition.
- Implement text-to-speech.
- Synchronise talking animations.
- Implement voice interruption.

Expected result:

Natural offline voice interaction.

## PHASE 7 — MEMORY

Objectives:
- Integrate SQLite.
- Store conversations.
- Implement persistent memory.
- Implement memory retrieval.
- Implement memory management controls.

Expected result:

The companion remembers relevant information across sessions.

## PHASE 8 — APPLICATION AWARENESS

Objectives:
- Detect active applications.
- Identify common application categories.
- Recognise application changes.
- Implement contextual behaviour.

Expected result:

The companion understands which application the user is working in.

## PHASE 9 — SCREEN AWARENESS

Objectives:
- Implement screen capture.
- Integrate local vision models.
- Understand selected screen content.
- Implement periodic analysis.
- Add privacy controls.

Expected result:

The companion can understand relevant information on the user's screen.

## PHASE 10 — ONLINE INTELLIGENCE

Objectives:
- Detect internet availability.
- Integrate web search.
- Integrate browser automation.
- Collect information.
- Summarise search results.
- Provide source references.

Expected result:

The companion can research online and explain findings.

## PHASE 11 — COMPUTER AUTOMATION

Objectives:
- Application launching.
- File searching.
- Basic file operations.
- Browser navigation.
- Form interaction.
- Permission management.

Expected result:

The companion can perform permitted computer tasks.

## PHASE 12 — BEHAVIOUR ENGINE

Objectives:
- Implement mood management.
- Implement idle behaviour.
- Implement greetings.
- Implement autonomous reactions.
- Implement break reminders.
- Implement activity-based behaviour.

Expected result:

The companion feels like a living digital character.

## PHASE 13 — OPTIMISATION AND STABILITY

Objectives:
- Reduce RAM consumption.
- Optimise GPU usage.
- Improve startup speed.
- Improve model loading.
- Fix animation issues.
- Test offline functionality.
- Test online functionality.
- Test long-running stability.

Expected result:

A stable, usable desktop companion.

---

# 17. PERFORMANCE REQUIREMENTS

The application must be optimised for the following hardware:

- 16 GB RAM.
- NVIDIA GPU with 6 GB VRAM.
- Intel i5 13th Generation processor.

Requirements:

- Avoid unnecessary background tasks.
- Avoid excessive GPU consumption.
- Use lightweight AI models.
- Use model unloading when appropriate.
- Avoid continuous high-frequency screen analysis.
- Maintain smooth character animations.
- Avoid freezing the desktop.
- Handle model failures gracefully.

AI inference and rendering should not block the main desktop interface.

The application should remain usable while AI tasks are running.

---

# 18. ERROR HANDLING AND RELIABILITY

The application must handle:

- Internet disconnection.
- Local model unavailable.
- GPU memory exhaustion.
- Speech recognition failure.
- Text-to-speech failure.
- Browser automation failure.
- Screen capture failure.
- Character model loading failure.
- Application startup failure.

A failure in one module should not unnecessarily crash the entire application.

The character should still be available if the AI service is temporarily unavailable.

The system must provide understandable error messages.

---

# 19. FUTURE FEATURES

These are not initial development requirements.

They can be considered after the main application becomes stable.

- Webcam-based interaction.
- Facial tracking.
- Lip synchronisation improvements.
- Multiple character models.
- More clothing options.
- Custom virtual environments.
- Advanced emotional intelligence.
- Mini-games.
- Character progression.
- Calendar integration.
- Productivity analytics.
- Mobile companion integration.
- Additional voice personalities.
- Advanced long-term learning.

Do not start these features during early development.

---

# 20. SUCCESS CRITERIA

The project will be considered successful when the following conditions are met.

### Character
- User's character is represented as a real 3D model.
- Character appearance remains consistent.
- Character animations work.
- Facial expressions work where supported.

### Desktop
- Character launches with Windows.
- Character remains available on the desktop.
- Character can be moved and resized.
- Desktop interactions work correctly.

### Offline AI
- Conversations work without internet.
- Voice interaction works without internet.
- Memory works without internet.
- Screen understanding works locally.
- Computer automation works locally.

### Online AI
- Internet searches work.
- Browser interactions work.
- Research results can be summarised.
- Sources can be provided.
- Follow-up questions work.

### Intelligence
- The system recognises the context of the user's activities.
- The system routes requests appropriately.
- The system remembers useful information.
- The system behaves consistently.

### Reliability
- The application does not require paid APIs.
- The application does not require subscriptions.
- The application does not have artificial trial expiry.
- The application can operate without internet.
- The application handles errors without unnecessary crashes.

---

# 21. AI CODING AGENT INSTRUCTIONS

These instructions are mandatory for every AI coding agent working on the project.

## 21.1 Project Documents

Maintain the following files:

1. `PRD.md`
2. `HANDOFF.md`
3. `TECHNICAL_DECISIONS.md`

### PRD.md

Contains the complete product requirements.

Rules:
- Treat as the source of truth.
- Do not independently rewrite it.
- Do not remove requirements.
- Do not change the project's direction.
- Modify only when the user explicitly approves a change.

### HANDOFF.md

Contains:
- Current development phase.
- Last completed task.
- Current working functionality.
- Files modified.
- Pending tasks.
- Known bugs.
- Blockers.
- Next recommended task.
- Testing status.

Update this file after each completed development task.

### TECHNICAL_DECISIONS.md

Contains:
- Technology choices.
- Architecture decisions.
- Reasons for decisions.
- Dependencies.
- Important implementation changes.
- Rejected alternatives where relevant.

## 21.2 Development Rules

Every agent must:

1. Read the PRD before working.
2. Read the latest HANDOFF.md.
3. Read TECHNICAL_DECISIONS.md.
4. Inspect the existing codebase.
5. Understand existing functionality.
6. Work on one task at a time.
7. Avoid unnecessary code changes.
8. Preserve working implementations.
9. Avoid rewriting completed modules.
10. Avoid unnecessary dependencies.
11. Avoid unnecessary documentation.
12. Test implemented functionality.
13. Update HANDOFF.md.
14. Record important decisions.
15. Report incomplete work honestly.

## 21.3 Token Efficiency

Token usage must be treated as a development resource.

The agent must not:

- Repeatedly explain the same architecture.
- Rebuild existing features.
- Reanalyse already verified functionality without a reason.
- Generate unnecessary files.
- Implement future features prematurely.
- Perform unrelated refactoring.
- Produce lengthy explanations of simple operations.
- Install dependencies without justification.

Preferred workflow:

**Understand → Plan → Implement → Test → Update Handoff.**

## 21.4 Phase Discipline

Only work on the current assigned phase.

Do not start future phases without approval.

If a dependency from a future phase is required, implement only the minimum interface needed.

## 21.5 Testing

Every task must include relevant testing.

The agent must report:

- What was implemented.
- What was tested.
- What passed.
- What failed.
- What remains incomplete.

Never mark an untested feature as complete.

## 21.6 Code Preservation

Existing working code must be preserved.

Before modifying a file:
- Inspect its current implementation.
- Understand its dependencies.
- Identify possible side effects.

Do not replace complete files unnecessarily.

Do not remove existing functionality to make new functionality easier.

---

# 22. FINAL PRODUCT REQUIREMENTS

The following principles are non-negotiable.

1. The character must be based on the supplied reference image.
2. The character must be genuinely 3D.
3. The companion must be available on the Windows desktop.
4. The application must start automatically.
5. Voice and text interactions must be supported.
6. Wake-word activation must be supported.
7. Offline AI must work.
8. Online research must work when internet is available.
9. Screen awareness must be supported.
10. Application awareness must be supported.
11. Local memory must persist.
12. Computer automation must be supported.
13. Autonomous character behaviour must be supported.
14. Privacy controls must be included.
15. The application must remain within the zero-budget requirement.
16. Hardware resources must be managed carefully.
17. The architecture must remain modular.
18. Development must be incremental.
19. Existing working functionality must be preserved.
20. The PRD must remain the project's source of truth.

---

# 23. FINAL PRODUCT VISION

The intended final experience:

The user starts their laptop.

The companion wakes up, performs its waking animation and greets the user.

The user can communicate through voice or text.

The companion understands the user's requests, remembers relevant information and recognises the applications being used.

When the user is coding, it can provide coding assistance.

When the user is reading a document, it can explain the content.

When the user wants current information, it can access the internet, search, research and explain the findings.

When the user is away, the character can sleep.

When the user returns, it wakes up.

When the internet is disconnected, its core intelligence and functionality continue working locally.

The character is not just a visual interface. It is the personality and presence of the entire AI system.

**The ultimate goal is to create a personal AI companion that lives on the computer, understands its environment, helps with real tasks and feels like a living digital character.**

END OF PRODUCT REQUIREMENTS DOCUMENT.
