import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("png");
Config.setOverwriteOutput(true);
Config.setConcurrency(2);
Config.setDisableSharedMemoryCapture(true);
Config.setChromiumOpenGlRenderer("angle");
