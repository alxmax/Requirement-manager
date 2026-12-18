// Append a {title, description, src} entry for each new MP4.
// Optional properties: topic, duration, poster, slides (array of [caption, URL]).
// Keep permanent URLs here, never a temporary signed redirect.
const walkthroughVideos = [
  {
    title: "Checking a repository with GitHub Copilot",
    description:
      "See which issues the engine flags and where Copilot helps a reviewer investigate them.",
    topic: "Repository review",
    duration: "3:30",
    src: "https://github.com/alxmax/Requirement-manager/releases/download/v8.33.1/RequirementManager_Copilot_Audit_Presentation.mp4",
    slides: [["Presentation slides", "./presentation-copilot-audit.pdf"]],
  },
  {
    title: "Auditing a component",
    description:
      "Follow a component from the first scan through human review, then read the resulting requirement map.",
    topic: "Audit mode",
    duration: "11:33",
    src: "https://github.com/alxmax/Requirement-manager/releases/download/v8.33.1/RequirementManager_Audit_Mode.mp4",
    slides: [
      ["Audit slides", "./RequirementManager_How_The_Engine_Audits.pdf"],
      ["Map guide", "./RequirementManager_How_To_Read_The_Map.pdf"],
    ],
  },
  // A title without a video source appears under Upcoming videos.
  // Add src and description to move it to the playable section.
  { topic: "Setup", title: "Drafting requirements from existing code" },
  { topic: "Clarity", title: "Turning vague requirements into testable cases" },
  { topic: "Live map", title: "Tracing a requirement to its code and tests" },
  { topic: "Mutation testing", title: "Which bugs would your tests miss?" },
  { topic: "GitHub Actions", title: "Catching drift in a pull request" },
  { topic: "MCP", title: "Giving AI assistants access to project requirements" },
];
