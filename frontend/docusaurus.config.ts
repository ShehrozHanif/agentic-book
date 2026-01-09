import { themes as prismThemes } from 'prism-react-renderer';
import type { Config } from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';

const config: Config = {
  title: 'AI Textbook Tutor',
  tagline: 'Learn from your textbook with AI-powered assistance',
  favicon: 'img/favicon.ico',

  // Production URL
  url: 'https://ai-textbook-tutor.example.com',
  baseUrl: '/',

  // GitHub pages deployment config (if needed)
  organizationName: 'your-org',
  projectName: 'ai-textbook-tutor',

  onBrokenLinks: 'throw',
  onBrokenMarkdownLinks: 'warn',

  i18n: {
    defaultLocale: 'en',
    locales: ['en'],
  },

  presets: [
    [
      'classic',
      {
        docs: {
          sidebarPath: './sidebars.ts',
          routeBasePath: 'book', // Book content at /book
        },
        blog: false, // Disable blog
        theme: {
          customCss: './src/css/custom.css',
        },
      } satisfies Preset.Options,
    ],
  ],

  themeConfig: {
    // Social card image
    image: 'img/social-card.jpg',
    navbar: {
      title: 'AI Textbook Tutor',
      logo: {
        alt: 'AI Textbook Tutor Logo',
        src: 'img/logo.svg',
      },
      items: [
        {
          type: 'docSidebar',
          sidebarId: 'bookSidebar',
          position: 'left',
          label: 'Book',
        },
        {
          href: '/chat',
          label: 'Ask Tutor',
          position: 'left',
        },
        {
          href: '/settings',
          label: 'Settings',
          position: 'right',
        },
      ],
    },
    footer: {
      style: 'dark',
      links: [
        {
          title: 'Book',
          items: [
            {
              label: 'Table of Contents',
              to: '/book/intro',
            },
          ],
        },
        {
          title: 'Help',
          items: [
            {
              label: 'How to Use',
              to: '/help',
            },
          ],
        },
      ],
      copyright: `AI Textbook Tutor - Built for learning`,
    },
    prism: {
      theme: prismThemes.github,
      darkTheme: prismThemes.dracula,
    },
  } satisfies Preset.ThemeConfig,
};

export default config;
