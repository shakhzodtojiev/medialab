import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("png");
Config.setOverwriteOutput(true);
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
