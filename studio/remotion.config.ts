import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("png");
Config.setOverwriteOutput(true);
// Remotion 4's default is the old bt601 table without a tag: players and YouTube then show shifted colours
Config.setColorSpace("bt709");
Config.setConcurrency(2);
Config.setDisableSharedMemoryCapture(true);
Config.setChromiumOpenGlRenderer("angle");
Config.addElementLibrary({
    'url': 'https://www.remotion.dev/elements'
});
Config.addElementLibrary({
    'url': 'https://remocn.dev/docs/typography',
    'displayName': 'Remocn'
});
Config.addElementLibrary({
    'url': 'https://snapcn.dev/docs/components',
    'displayName': 'snapcn'
});
