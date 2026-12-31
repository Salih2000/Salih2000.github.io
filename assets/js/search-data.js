
const currentUrl = window.location.href;
const siteUrl = "https://salihkilic.net";
let updatedUrl = currentUrl.replace("https://salihkilic.net", "");
if (currentUrl.length == updatedUrl.length && currentUrl.startsWith("http://127.0.0.1")) {
  const otherSiteUrl = siteUrl.replace("localhost", "127.0.0.1");
  updatedUrl = currentUrl.replace(otherSiteUrl + "", "");
}
if ("".length > 0) {
  updatedUrl = updatedUrl.replace("/", "");
}
// get the ninja-keys element
const ninja = document.querySelector('ninja-keys');

// add the home and posts menu items
ninja.data = [{
    id: "nav-about",
    title: "About",
    section: "Navigation menu",
    handler: () => {
      window.location.href = "/";
    },
  },{id: "nav-blog",
          title: "Blog",
          description: "",
          section: "Navigation menu",
          handler: () => {
            window.location.href = "/blog/";
          },
        },{id: "nav-repositories",
          title: "Repositories",
          description: "My public code repositories on GitHub.",
          section: "Navigation menu",
          handler: () => {
            window.location.href = "/repositories/";
          },
        },{id: "nav-cv",
          title: "CV",
          description: "My work experience, SAS programming and data management projects, skills and SAS certificates. You can also download the CV as a PDF, in full or on one page.",
          section: "Navigation menu",
          handler: () => {
            window.location.href = "/cv/";
          },
        },{id: "post-replacing-minio-open-source-is-a-license-not-a-promise",
        
          title: "Replacing MinIO: open source is a license, not a promise",
        
        description: "MinIO's community edition was wound down step by step and its Docker images are gone. How I replaced it in a product that shipped with it, the MinIO alternatives I looked at, and what it taught me about open source.",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/replacing-minio/";
          
        },
      },{id: "post-why-i-moved-my-site-from-react-js-to-jekyll",
        
          title: "Why I moved my site from React.js to Jekyll",
        
        description: "The story of why I moved my personal site, which started as a React.js project, to Jekyll/GitHub Pages.",
        section: "Posts",
        handler: () => {
          
            window.location.href = "/blog/2026/neden-jekyll-tasidim/";
          
        },
      },{id: "news-my-new-blog-is-now-live-sparkles",
          title: 'My new blog is now live! ✨',
          description: "",
          section: "News",},{id: "news-notice",
          title: 'Notice',
          description: "To my friends, family, colleagues, partners and allies: I&#39;ll be away from 5 to 31 December (05.12.2026 – 31.12.2026), doing my military service. I won&#39;t have internet access during that time, and only limited access to my phone. I&#39;ll be back in the first week of January. See you soon!",
          section: "News",handler: () => {
              window.location.href = "/news/military-service/";
            },},{
        id: 'social-linkedin',
        title: 'LinkedIn',
        section: 'Socials',
        handler: () => {
          window.open("https://www.linkedin.com/in/salih-abdullah-kilic", "_blank");
        },
      },{
        id: 'social-github',
        title: 'GitHub',
        section: 'Socials',
        handler: () => {
          window.open("https://github.com/Salih2000", "_blank");
        },
      },{
        id: 'social-email',
        title: 'Send an email',
        section: 'Socials',
        handler: () => {
          window.open("mailto:%73%61%6C%69%68%61%62%64%75%6C%6C%61%68%6B%69%6C%69%63@%67%6D%61%69%6C.%63%6F%6D", "_blank");
        },
      },{
        id: 'social-medium',
        title: 'Medium',
        section: 'Socials',
        handler: () => {
          window.open("https://medium.com/@salihabdullahkilic", "_blank");
        },
      },{
        id: 'social-cv',
        title: 'CV',
        section: 'Socials',
        handler: () => {
          window.open("/assets/pdf/en-us/resume.pdf", "_blank");
        },
      },{
        id: 'social-youtube',
        title: 'YouTube',
        section: 'Socials',
        handler: () => {
          window.open("https://youtube.com/@salihabdullahkilic", "_blank");
        },
      },{
          id: 'lang-tr-tur',
          title: 'tr-tur',
          section: 'Languages',
          handler: () => {
            window.location.href = "/tr-tur" + updatedUrl;
          },
        },{
      id: 'light-theme',
      title: 'Change theme to light',
      description: 'Change the theme of the site to Light',
      section: 'Theme',
      handler: () => {
        setThemeSetting("light");
      },
    },
    {
      id: 'dark-theme',
      title: 'Change theme to dark',
      description: 'Change the theme of the site to Dark',
      section: 'Theme',
      handler: () => {
        setThemeSetting("dark");
      },
    },
    {
      id: 'system-theme',
      title: 'Use system default theme',
      description: 'Change the theme of the site to System Default',
      section: 'Theme',
      handler: () => {
        setThemeSetting("system");
      },
    },];
