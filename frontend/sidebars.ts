import type { SidebarsConfig } from '@docusaurus/plugin-content-docs';

/**
 * Sidebar configuration for book chapters.
 * This will be populated with actual book content.
 */
const sidebars: SidebarsConfig = {
  bookSidebar: [
    'intro',
    {
      type: 'category',
      label: 'Chapters',
      items: [
        // Chapters will be added here as the book content is loaded
        // Example:
        // 'chapter-1',
        // 'chapter-2',
      ],
    },
  ],
};

export default sidebars;
