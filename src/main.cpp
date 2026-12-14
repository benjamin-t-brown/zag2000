#include "game/GameManager.h"
#include "lib/sdl2w/AssetLoader.h"
#include "lib/sdl2w/Draw.h"
#include "lib/sdl2w/EmscriptenHelpers.h"
#include "lib/sdl2w/Events.h"
#include "lib/sdl2w/Init.h"
#include "lib/sdl2w/L10n.h"
#include "lib/sdl2w/Logger.h"
#include <SDL2/SDL_timer.h>
#ifdef __vita__
#include <SDL2/SDL_image.h>
#endif

void runProgram(int argc, char** argv) {
  const int w = 640;
  const int h = 480;

  sdl2w::Store store;
  sdl2w::Window window(store,
                       {
                           .mode = sdl2w::DrawMode::GPU,
                           .title = "Zag 2000",
                           .w = !emshelpers::isEmscriptenEnv() ? w * 2 : w,
                           .h = !emshelpers::isEmscriptenEnv() ? h * 2 : h,
                           .x = 25, // SDL_WINDOWPOS_UNDEFINED
                           .y = 50, // SDL_WINDOWPOS_UNDEFINED
                           .renderW = w,
                           .renderH = h,
                       });
  sdl2w::L10n::init(std::vector<std::string>({"en", "la"}));
  sdl2w::setupStartupArgs(argc, argv, window);
  // sdl2w::L10n::setLanguage("default"); // FOR DEBUG
  window.getDraw().setBackgroundColor({0, 0, 0});
  window.getStore().loadAndStoreFont("default", "assets/monofonto.ttf");

  sdl2w::AssetLoader assetLoader(window.getDraw(), window.getStore());
  assetLoader.loadAssetsFromFile(sdl2w::ASSET_FILE, "assets/assets.txt");

  sdl2w::Draw& d = window.getDraw();
  program::GameManager game(window);
  game.load();
  window.setSoundPct(33);

  auto& events = window.getEvents();
  events.setKeyboardEvent(sdl2w::ON_KEY_DOWN, [&](std::string_view key, int) {
    game.handleKeyPress(std::string(key));
  });
  events.setKeyboardEvent(sdl2w::ON_KEY_UP, [&](std::string_view key, int) {
    game.handleKeyRelease(std::string(key));
  });

  auto _initializeLoop = [&]() {
    sdl2w::renderSplash(window);
    return true;
  };

  auto _onInitialized = [&]() {
#ifdef __vita__
    if (SDL_Surface* bezelSurf = IMG_Load("app0:assets/vita_bezel.png")) {
      SDL_Texture* bezelTex = window.getDraw().createTexture(bezelSurf);
      SDL_FreeSurface(bezelSurf);
      if (bezelTex) {
        store.storeTexture("__vita_bezel", bezelTex);
        window.getDraw().setBezelTexture(bezelTex);
      }
    }
#endif
    game.start();
  };

  auto _mainLoop = [&]() {
    d.setBackgroundColor({10, 10, 10});

#ifndef __EMSCRIPTEN__
    if (window.getEvents().isKeyPressed("Escape")) {
      return false;
    }
#endif

    game.update(std::min(window.getDeltaTime(), 100));
    game.render();
    return true;
  };

  window.startRenderLoop(_initializeLoop, _onInitialized, _mainLoop);
}

int main(int argc, char** argv) {
#ifdef __vita__
  sdl2w::Logger::setLogToFile(true, "ux0:data/ZAG2000/output.log");
#endif
  LOG(INFO) << "Start program" << LOG_ENDL;
  try {
    sdl2w::Window::init();
    srand(time(NULL));

    runProgram(argc, argv);

    sdl2w::Window::unInit();
  } catch (const std::string& e) {
    LOG(ERROR) << e << LOG_ENDL;
  } catch (const std::exception& e) {
    LOG(ERROR) << e.what() << LOG_ENDL;
  }
  LOG(INFO) << "End program" << LOG_ENDL;
  return 0;
}
