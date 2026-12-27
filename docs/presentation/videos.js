// Append a {title, description, src} entry for each new MP4.
// Optional properties: topic, duration, poster, slides (array of [caption, URL]).
// Keep permanent URLs here, never a temporary signed redirect.
const release = "https://github.com/alxmax/Requirement-manager/releases/download/";
const walkthroughVideos = [
  {
    title: "What Requirement Manager does",
    description:
      "A rule changes, the code does not, and the tests still pass. See how the gate notices.",
    topic: "Introduction",
    duration: "1:07",
    poster: "./presentation/posters/intro.webp",
    src: release + "v9.6.2/RequirementManager_Intro.mp4",
  },
  {
    title: "Drafting requirements from existing code",
    description:
      "Start with a project that has no requirements: one draft per file, then the first one confirmed, tested and checked.",
    topic: "Setup",
    duration: "1:46",
    poster: "./presentation/posters/setup.webp",
    src: release + "v9.6.2/RequirementManager_Setup_Drafting_Requirements.mp4",
  },
  {
    title: "Turning vague requirements into testable cases",
    description:
      "Two rules nobody can measure become numbers and examples that a test can check.",
    topic: "Clarity",
    duration: "1:07",
    poster: "./presentation/posters/clarity.webp",
    src: release + "v9.6.2/RequirementManager_Clarity_Vague_Requirements.mp4",
  },
  {
    title: "Reviewing requirements in your browser",
    description:
      "Read only what changed, answer a question, and confirm with one click. The page writes your answer into the file.",
    topic: "Review page",
    duration: "1:27",
    poster: "./presentation/posters/review.webp",
    src: release + "v9.6.2/RequirementManager_Review_Page.mp4",
  },
  {
    title: "Tracing a requirement to its code and tests",
    description:
      "From a number in the code to the rule, the reason behind it, its tests and its history.",
    topic: "Traceability",
    duration: "0:59",
    poster: "./presentation/posters/trace.webp",
    src: release + "v9.6.2/RequirementManager_Map_Tracing_A_Requirement.mp4",
  },
  {
    title: "Catching drift in a pull request",
    description:
      "One step in the workflow stops a merge when a rule changed and its code did not.",
    topic: "GitHub Actions",
    duration: "1:08",
    poster: "./presentation/posters/pull-request.webp",
    src: release + "v9.6.2/RequirementManager_CI_Drift_In_A_Pull_Request.mp4",
  },
  {
    title: "Giving AI assistants access to project requirements",
    description:
      "Eleven tools, all of them read-only, so an assistant starts from what was agreed.",
    topic: "MCP",
    duration: "0:59",
    poster: "./presentation/posters/mcp.webp",
    src: release + "v9.6.2/RequirementManager_MCP_AI_Assistants.mp4",
  },
  {
    title: "Auditing a component",
    description:
      "Every link is fine and the tests pass, but the code does something else. The engine checks, an assistant reads, a person decides.",
    topic: "Audit",
    duration: "2:13",
    poster: "./presentation/posters/audit.webp",
    src: release + "v9.6.2/RequirementManager_Auditing_A_Component.mp4",
  },
  {
    title: "Checking a repository with GitHub Copilot",
    description:
      "See which issues the engine flags and where Copilot helps a reviewer investigate them. Recorded with version 8.33.",
    topic: "Repository review",
    duration: "3:30",
    src: release + "v8.33.1/RequirementManager_Copilot_Audit_Presentation.mp4",
    slides: [["Presentation slides", "./presentation-copilot-audit.pdf"]],
  },
  // A title without a video source appears under Upcoming videos.
];
