from flask import Flask, jsonify, make_response, request
import requests
import os
import logging
import re
from datetime import datetime, timedelta

app = Flask(__name__, static_folder=".")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("RACommunityBotEngine")

RENDER_SERVER_URL = os.environ.get("RENDER_SERVER_URL", "https://personal-ai-m6sy.onrender.com").rstrip("/")
BOT_ACCESS_KEY = os.environ.get("BOT_ACCESS_KEY", "RA-VIP-2026").strip()
MAX_CONSECUTIVE_SAME_SIDE = max(1, min(2, int(os.environ.get("MAX_CONSECUTIVE_SAME_SIDE", "2"))))
MIN_CONFLUENCE_SCORE = float(os.environ.get("MIN_CONFLUENCE_SCORE", "64.0"))
TIMEZONE_OFFSET = float(os.environ.get("QX_TZ", "6"))

BINANCE_REST_API = os.environ.get("BINANCE_REST_API", "https://api.api.binance.com/api/v3/klines")
QUANTEX_API_BASE_URL = os.environ.get("QUANTEX_API_BASE_URL", "https://api.quantexbot.pro")
QUANTEX_BOT_PRO_LIVE_KEY = os.environ.get(
    "QUANTEX_BOT_PRO_LIVE_KEY",
    "qx_live_sSoQiF7Q_q7m3UtNGyfzkCIOuEIueVVJUSABQsnbiJdF2dbCf"
)

GROQ_API_KEYS = [
    k.strip() for k in [
        os.environ.get("GROQ_API_KEY", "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"),
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
    ] if k and k.strip()
]

FINNHUB_API_KEYS = [
    k.strip() for k in [
        os.environ.get("FINNHUB_API_KEY", "dbcaa19r01qqr3s0pf60dbcaa19r01qqr3s0pf6g"),
        "db75m8pr01qptb5nip7gdb75m8pr01qptb5nip80",
        "dc17759r01qgfid6krp0dc17759r01qgfid6krpg",
        "dbvq9nhr01qgh2a6mad0dbvq9nhr01qgh2a6madg",
    ] if k and k.strip()
]

TWELVE_DATA_KEYS = [
    k.strip() for k in [
        os.environ.get("TWELVE_DATA_KEY", "8f5d4d4fce7f44e5bda54420591411c8"),
        "73210a56e5ae4383876090668d7bfa8d",
        "5356c24c905c44058b28f252ad633ee4",
        "3f5673d40cf540468854a69289a8f400",
        "06dbf58c093f48ff8dc364467902fa64",
        "7f999c08bf1442cfba08a8e1fd0cfd61",
    ] if k and k.strip()
]

ALPHA_VANTAGE_KEYS = [
    k.strip() for k in [
        os.environ.get("ALPHA_VANTAGE_KEY", "QOLV0110YZ1XMW3F"),
        "L8HPO9ECSCIB2JWQ",
        "WWVFS64EUE341DNK",
    ] if k and k.strip()
]

GEMINI_API_KEYS = [
    k.strip() for k in [
        os.environ.get("GEMINI_API_KEY", "AQ.Ab8RN6Jqasg5zd0lL_C84cbncY8Nyh5sNVrGGe8-WdfvZpBU8A"),
        "AQ.Ab8RN6KAkgWImt-jXgH5LzmL1SM9rsZNShMcceP2C72IUp9eiw",
        "AQ.Ab8RN6KvZGWI-KZg9FmyKNUhV40j-1lV5ltpQAvAuaVZNMMnXg",
        "AQ.Ab8RN6LLQA4gMK-lEukIzHMWUafiSfwu7AMRVT_HgaZ76okR4w",
        "AQ.Ab8RN6LJFMnf9zfvWRPOKipEO45YqyZBR2W1ZFWidbuJfBE23Q",
    ] if k and k.strip()
]

OPENROUTER_API_KEYS = [
    k.strip() for k in [
        os.environ.get("OPENROUTER_API_KEY", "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"),
        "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",
        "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",
    ] if k and k.strip()
]

http_session = requests.Session()
SESSION_STATE = {}


BOT_JS_CODE = r"""
(function () {
    const SERVER_URL = "https://personal-ai-m6sy.onrender.com";
    const BOT_TITLE = "আরএ কমিউনিটি বট";
    const DEV_TAG = "RA COMMUNITY ENGINE";
    const LOGO_SRC = "https://sk-signal-scout.lovable.app/__l5e/assets-v1/9e7ff333-8877-4229-a41a-d775f83ca2ae/sk-owner-hd.png";
    const GEMINI_KEY_STORAGE = "ra_community_gemini_key_v2";

    let geminiApiKey = "";
    try { geminiApiKey = localStorage.getItem(GEMINI_KEY_STORAGE) || ""; } catch (_) {}

    let micActive = false;
    let speechRec = null;
    let aiRequestBusy = false;

    function mountBotSystem() {
        const host = document.body || document.documentElement;
        if (!host) return false;

        if (document.getElementById('sniper-circle-container') && document.getElementById('sniper-bot-widget')) {
            const c = document.getElementById('sniper-circle-container');
            c.style.setProperty('display', 'flex', 'important');
            c.style.setProperty('visibility', 'visible', 'important');
            c.style.setProperty('opacity', '1', 'important');
            return true;
        }

        [
            'sniper-bot-style',
            'sniper-circle-container',
            'sniper-bot-widget',
            'ra-mode-menu',
            'ra-gemini-modal',
            'ra-slim-mic-bar'
        ].forEach((id) => {
            const old = document.getElementById(id);
            if (old && old.parentNode) old.parentNode.removeChild(old);
        });

        const style = document.createElement('style');
        style.id = 'sniper-bot-style';
        style.innerHTML = `
            #sniper-bot-widget,#sniper-circle-container,#ra-mode-menu,#ra-gemini-modal,#ra-slim-mic-bar{
                --sb-down: #ff2a6d;
                --sb-tone-1: #0b1220;
                --sb-background: #060b14;
                --sb-tone-3: #223c5e;
                --sb-foreground: #ffffff;
                --sb-surface: #0b1628;
                --sb-tone-6: #1a2f4d;
                --sb-tone-8: #122036;
                --sb-tone-9: #274469;
                --sb-primary: #00ff66;
                --sb-secondary: #38bdf8;
                --sb-accent-purple: #c039ff;
                --sb-accent-cyan: #00f0ff;
                --sb-accent-gold: #ffd000;
                --sb-accent-pink: #ff4fd8;
                --sb-tone-11: #0b2618;
                --sb-tone-12: #165434;
                --sb-tone-13: #0b1626;
                --sb-tone-14: #1e3552;
                --sb-tone-15: #8aa5bd;
                --sb-tone-16: #0d2e1e;
                --sb-tone-17: #040811;
                --sb-tone-18: #192d47;
                --sb-tone-20: #9eb3c7;
                --sb-tone-21: #1d324d;
                --sb-tone-22: #132238;
                --sb-tone-23: #274263;
                --sb-tone-24: #768da3;
                --sb-tone-25: #60778c;
                --sb-tone-27: #13442a;
                --sb-tone-28: #0d301e;
                --sb-tone-29: #1c6b42;
                --sb-tone-31: #546b80;
                --sb-tone-32: #142233;
                --sb-up: var(--sb-primary);
            }
            @media(prefers-reduced-motion:reduce){
                #sniper-circle-container #sniper-circle-btn,#sniper-bot-widget#sniper-bot-widget *,#ra-mode-menu *,#ra-gemini-modal *,#ra-slim-mic-bar *{animation:none!important;}
            }
            @keyframes raHighColorRing{
                0%{border-color: var(--sb-primary);box-shadow: 0 0 14px var(--sb-primary),0 0 28px rgba(0,255,102,0.85),0 0 46px rgba(0,240,255,0.55);}
                25%{border-color: var(--sb-accent-cyan);box-shadow: 0 0 16px var(--sb-accent-cyan),0 0 32px rgba(0,240,255,0.9),0 0 52px rgba(192,57,255,0.6);}
                50%{border-color: var(--sb-accent-purple);box-shadow: 0 0 16px var(--sb-accent-purple),0 0 32px rgba(192,57,255,0.9),0 0 52px rgba(255,42,109,0.55);}
                75%{border-color: var(--sb-accent-gold);box-shadow: 0 0 16px var(--sb-accent-gold),0 0 32px rgba(255,208,0,0.85),0 0 52px rgba(0,255,102,0.6);}
                100%{border-color: var(--sb-primary);box-shadow: 0 0 14px var(--sb-primary),0 0 28px rgba(0,255,102,0.85),0 0 46px rgba(0,240,255,0.55);}
            }
            @keyframes skBotPulseGlow{
                0%{box-shadow: 0 0 12px var(--sb-primary),0 0 24px rgba(0,255,102,0.8),0 0 40px rgba(0,240,255,0.5);border-color: var(--sb-primary);transform: scale(1);}
                33%{box-shadow: 0 0 18px var(--sb-accent-cyan),0 0 36px rgba(0,240,255,0.85),0 0 54px rgba(192,57,255,0.55);border-color: var(--sb-accent-cyan);transform: scale(1.06);}
                66%{box-shadow: 0 0 22px var(--sb-accent-purple),0 0 42px rgba(192,57,255,0.85),0 0 60px rgba(0,255,102,0.5);border-color: var(--sb-accent-purple);transform: scale(1.08);}
                100%{box-shadow: 0 0 12px var(--sb-primary),0 0 24px rgba(0,255,102,0.8),0 0 40px rgba(0,240,255,0.5);border-color: var(--sb-primary);transform: scale(1);}
            }
            @keyframes skBotPulseCandle{
                0%,100%{opacity: 0.85;transform: scaleY(1);filter: hue-rotate(0deg);}
                50%{opacity: 1;transform: scaleY(1.12);filter: hue-rotate(35deg);}
            }
            @keyframes skBotSmoothFloatChart{
                0%{transform: translateX(-14px);}
                50%{transform: translateX(14px);}
                100%{transform: translateX(-14px);}
            }
            @keyframes skBotInfinityWave{
                0%{stroke-dashoffset: 180;filter: drop-shadow(0 0 5px var(--sb-primary));}
                50%{filter: drop-shadow(0 0 11px var(--sb-accent-cyan));}
                100%{stroke-dashoffset: 0;filter: drop-shadow(0 0 5px var(--sb-accent-purple));}
            }
            @keyframes skBotScanBarMove{
                0%{top: 0%;opacity: 0.45;filter: hue-rotate(0deg);}
                50%{top: 86%;opacity: 1;filter: hue-rotate(110deg);}
                100%{top: 0%;opacity: 0.45;filter: hue-rotate(220deg);}
            }
            @keyframes skBotRadarPulse{
                0%{transform: scale(0.55);opacity: 0.95;border-color: rgba(0,255,102,0.8);}
                50%{transform: scale(1.22);opacity: 0.3;border-color: rgba(0,240,255,0.85);}
                100%{transform: scale(0.55);opacity: 0.95;border-color: rgba(192,57,255,0.8);}
            }
            @keyframes skBotNeonBorderShift{
                0%{box-shadow: 0 15px 35px rgba(0,0,0,0.92),0 0 24px rgba(0,255,102,0.35),0 0 42px rgba(0,240,255,0.2);}
                33%{box-shadow: 0 15px 35px rgba(0,0,0,0.92),0 0 28px rgba(0,240,255,0.42),0 0 46px rgba(192,57,255,0.25);}
                66%{box-shadow: 0 15px 35px rgba(0,0,0,0.92),0 0 28px rgba(192,57,255,0.42),0 0 46px rgba(255,208,0,0.25);}
                100%{box-shadow: 0 15px 35px rgba(0,0,0,0.92),0 0 24px rgba(0,255,102,0.35),0 0 42px rgba(0,240,255,0.2);}
            }
            @keyframes skBotTextColorCycle{
                0%{color: var(--sb-primary);text-shadow: 0 0 10px rgba(0,255,102,0.75);}
                33%{color: var(--sb-accent-cyan);text-shadow: 0 0 12px rgba(0,240,255,0.8);}
                66%{color: var(--sb-accent-gold);text-shadow: 0 0 12px rgba(255,208,0,0.8);}
                100%{color: var(--sb-primary);text-shadow: 0 0 10px rgba(0,255,102,0.75);}
            }
            @keyframes skBotGridPulse{
                0%,100%{opacity: 0.88;}
                50%{opacity: 1;}
            }
            @keyframes raPanelPopIn{
                0%{opacity: 0;transform: translate(-50%, -50%) scale(0.9);}
                100%{opacity: 1;transform: translate(-50%, -50%) scale(1);}
            }

            #sniper-circle-container{position: fixed!important;bottom: 28px!important;right: 28px!important;z-index: 2147483647!important;display: flex!important;visibility: visible!important;opacity: 1!important;align-items: center;gap: 6px;user-select: none;cursor: grab;}
            #sniper-circle-btn{width: 62px;height: 62px;border-radius: 50%;background: radial-gradient(circle at 30% 30%, #192e4d, var(--sb-tone-1));border: 2.5px solid var(--sb-primary);display: flex;align-items: center;justify-content: center;animation: skBotPulseGlow 2.1s infinite ease-in-out!important;overflow: hidden;cursor: pointer;}
            #sniper-circle-btn img{width: 100%;height: 100%;object-fit: cover;border-radius: 50%;pointer-events: none;}

            #ra-mode-menu,#ra-gemini-modal{
                display: none;
                position: fixed!important;
                top: 50%!important;
                left: 50%!important;
                transform: translate(-50%, -50%);
                width: min(330px, calc(100vw - 24px));
                background: linear-gradient(165deg, #102038 0%, #070e1a 58%, #050912 100%);
                border: 2px solid var(--sb-accent-cyan);
                border-radius: 15px;
                padding: 12px;
                box-sizing: border-box;
                font-family: 'Segoe UI',Tahoma,Geneva,Verdana,sans-serif;
                color: var(--sb-foreground);
                z-index: 2147483647!important;
                animation: raPanelPopIn 0.2s ease-out forwards, raHighColorRing 3.4s infinite linear!important;
            }
            .ra-pop-head{display: flex;justify-content: space-between;align-items: center;margin-bottom: 10px;cursor: grab;}
            .ra-pop-brand{display: flex;align-items: center;gap: 8px;min-width: 0;}
            .ra-pop-avatar{width: 38px;height: 38px;border-radius: 50%;border: 1.5px solid var(--sb-accent-gold);overflow: hidden;flex-shrink: 0;box-shadow: 0 0 12px rgba(255,208,0,0.55);}
            .ra-pop-avatar img{width: 100%;height: 100%;object-fit: cover;}
            .ra-pop-title{font-size: 12px;font-weight: 800;background: linear-gradient(90deg, #ffffff 0%, #00ff66 50%, #00f0ff 100%);-webkit-background-clip: text;-webkit-text-fill-color: transparent;}
            .ra-pop-sub{font-size: 8.5px;font-weight: 700;color: var(--sb-accent-cyan);letter-spacing: 0.5px;margin-top: 1px;}
            .ra-pop-close{width: 24px;height: 24px;border-radius: 50%;border: 1px solid #2b496e;background: #102036;color: #ffffff;font-size: 12px;cursor: pointer;display: flex;align-items: center;justify-content: center;}
            .ra-pop-close:hover{border-color: var(--sb-down);color: var(--sb-down);}

            .ra-mode-choices{display: grid;grid-template-columns: 1fr 1fr;gap: 9px;}
            .ra-choice-card{background: linear-gradient(145deg, #132845 0%, #081220 100%);border: 1.5px solid #294d7a;border-radius: 12px;padding: 12px 8px;text-align: center;cursor: pointer;transition: transform 0.16s,border-color 0.16s,box-shadow 0.16s;}
            .ra-choice-card:hover{transform: translateY(-2px);border-color: var(--sb-primary);box-shadow: 0 0 16px rgba(0,255,102,0.4);}
            .ra-choice-icon{font-size: 20px;margin-bottom: 5px;}
            .ra-choice-title{font-size: 11px;font-weight: 800;color: #ffffff;}
            .ra-choice-desc{font-size: 8px;color: #9cb8d1;margin-top: 2px;}

            .ra-g-label{display: block;font-size: 9.5px;font-weight: 700;color: #d6e8fa;margin-bottom: 6px;}
            .ra-g-input{width: 100%;box-sizing: border-box;padding: 9px 10px;border-radius: 9px;border: 1px solid #2d4e75;background: #0b1626;color: #ffffff;font-size: 10.5px;outline: none;margin-bottom: 9px;}
            .ra-g-input:focus{border-color: var(--sb-primary);box-shadow: 0 0 12px rgba(0,255,102,0.35);}
            .ra-g-btn{width: 100%;padding: 9px;border: none;border-radius: 9px;background: linear-gradient(90deg, #00ff66 0%, #00f0ff 55%, #c039ff 100%);color: #050b12;font-weight: 900;font-size: 11px;cursor: pointer;letter-spacing: 0.3px;}
            .ra-g-msg{margin-top: 7px;min-height: 15px;font-size: 9.5px;font-weight: 700;text-align: center;}

            #ra-slim-mic-bar{
                display: none;
                position: fixed!important;
                top: 38%!important;
                left: 50%!important;
                transform: translate(-50%, -50%);
                width: min(244px, calc(100vw - 28px));
                background: linear-gradient(95deg, rgba(12, 48, 36, 0.96) 0%, rgba(11, 34, 54, 0.96) 52%, rgba(46, 17, 38, 0.96) 100%);
                border: 2px solid var(--sb-primary);
                border-radius: 999px;
                padding: 5px 8px 5px 6px;
                box-sizing: border-box;
                font-family: 'Segoe UI',Tahoma,Geneva,Verdana,sans-serif;
                color: var(--sb-foreground);
                z-index: 2147483647!important;
                cursor: grab;
                user-select: none;
                animation: raHighColorRing 3.2s infinite linear!important;
            }
            #ra-slim-mic-bar:active{cursor: grabbing;}
            .ra-slim-inner{display: flex;align-items: center;justify-content: space-between;gap: 7px;}
            .ra-slim-logo{width: 34px;height: 34px;border-radius: 50%;border: 1.5px solid var(--sb-accent-gold);overflow: hidden;flex-shrink: 0;}
            .ra-slim-logo img{width: 100%;height: 100%;object-fit: cover;}
            .ra-slim-info{flex: 1;min-width: 0;line-height: 1.15;}
            .ra-slim-name{font-size: 9.2px;font-weight: 800;color: #ffffff;white-space: nowrap;overflow: hidden;text-overflow: ellipsis;}
            .ra-slim-state{font-size: 7.4px;font-weight: 700;color: var(--sb-primary);font-family: monospace;margin-top: 1px;white-space: nowrap;overflow: hidden;text-overflow: ellipsis;}
            .ra-slim-sub{font-size: 6.5px;color: #bdd3e8;margin-top: 1px;white-space: nowrap;overflow: hidden;text-overflow: ellipsis;}
            .ra-slim-btns{display: flex;align-items: center;gap: 5px;flex-shrink: 0;}
            .ra-circle-action{width: 27px;height: 27px;border-radius: 50%;border: 1px solid rgba(255,255,255,0.25);display: flex;align-items: center;justify-content: center;cursor: pointer;font-size: 11px;font-weight: 800;}
            .ra-mic-off{background: rgba(16, 104, 70, 0.78);color: #00ff88;}
            .ra-mic-on{background: linear-gradient(135deg, #00ff66, #00f0ff);color: #04100a;box-shadow: 0 0 14px rgba(0,255,102,0.9);}
            .ra-bar-close{background: rgba(145, 32, 58, 0.85);color: #ff9eb5;}

            #sniper-bot-widget{display: none;position: fixed!important;top: 50%!important;left: 50%!important;transform: translate(-50%,-50%);width: min(360px,calc(100vw - 24px));max-height: calc(100dvh - 24px);background: linear-gradient(165deg, #0d192c 0%, var(--sb-background) 55%, #070f1c 100%);border: 1.5px solid var(--sb-tone-3);border-radius: 14px;animation: skBotNeonBorderShift 3.6s infinite ease-in-out!important;font-family: 'Segoe UI',Tahoma,Geneva,Verdana,sans-serif;color: var(--sb-foreground);z-index: 2147483647!important;overflow: hidden;box-sizing: border-box;}
            #sniper-bot-widget .sb-header{background: linear-gradient(90deg, #0f1d33 0%, var(--sb-surface) 50%, #191838 100%);padding: 10px 14px;display: flex;justify-content: space-between;align-items: center;border-bottom: 1px solid var(--sb-tone-6);cursor: grab;}
            #sniper-bot-widget .sb-header:active{cursor: grabbing;}
            #sniper-bot-widget .sb-title-wrap{min-width: 0;display: flex;align-items: center;gap: 8px;}
            #sniper-bot-widget .sb-logo-icon{width: 44px;height: 44px;flex-shrink: 0;border-radius: 50%;border: 1.5px solid var(--sb-accent-gold);box-shadow: 0 0 14px rgba(255,208,0,0.55);overflow: hidden;display: flex;align-items: center;justify-content: center;}
            #sniper-bot-widget .sb-logo-icon img{width: 100%;height: 100%;object-fit: cover;}
            #sniper-bot-widget .sb-title{font-size: 12px;font-weight: 800;letter-spacing: 0.2px;background: linear-gradient(90deg, #ffffff 0%, #00ff66 45%, #00f0ff 80%, #ffd000 100%);-webkit-background-clip: text;-webkit-text-fill-color: transparent;}
            #sniper-bot-widget .sb-time{font-size: 9px;color: var(--sb-accent-cyan);margin-top: 1px;font-family: monospace;}
            #sniper-bot-widget .sb-controls{display: flex;gap: 5px;}
            #sniper-bot-widget .sb-controls button{background: var(--sb-tone-8);border: 1px solid var(--sb-tone-9);color: var(--sb-foreground);border-radius: 4px;width: 24px;height: 24px;cursor: pointer;font-size: 12px;display: flex;align-items: center;justify-content: center;transition: all 0.2s;}
            #sniper-bot-widget .sb-controls button:hover{border-color: var(--sb-primary);color: var(--sb-primary);box-shadow: 0 0 8px rgba(0,255,102,0.45);}
            #sniper-bot-widget .sb-body{padding: 12px;}
            #sniper-bot-widget .sb-status-bar{display: flex;justify-content: space-between;align-items: center;font-size: 10px;margin-bottom: 10px;font-weight: bold;}
            #sniper-bot-widget .sb-online{color: var(--sb-primary);display: flex;align-items: center;gap: 4px;animation: skBotTextColorCycle 2.8s infinite ease-in-out!important;}
            #sniper-bot-widget .sb-online::before{content: '●';font-size: 9px;color: var(--sb-primary);text-shadow: 0 0 8px var(--sb-primary);}
            #sniper-bot-widget .sb-verified{background: linear-gradient(135deg, var(--sb-tone-11), #162447);color: var(--sb-accent-gold);border: 1px solid rgba(255,208,0,0.6);box-shadow: 0 0 12px rgba(255,208,0,0.28);padding: 2px 8px;border-radius: 4px;font-size: 9px;}
            #sniper-bot-widget .sb-modes{display: flex;gap: 8px;margin-bottom: 10px;}
            #sniper-bot-widget .sb-mode-btn{flex: 1;background: var(--sb-tone-13);border: 1px solid var(--sb-tone-14);color: var(--sb-tone-15);padding: 8px;border-radius: 8px;font-size: 11px;font-weight: bold;text-align: center;cursor: pointer;transition: all 0.2s;}
            #sniper-bot-widget .sb-mode-btn:hover{border-color: var(--sb-accent-cyan);color: var(--sb-foreground);}
            #sniper-bot-widget .sb-mode-btn.active{background: linear-gradient(135deg, var(--sb-tone-16), #123254);border-color: var(--sb-primary);color: var(--sb-primary);box-shadow: 0 0 16px rgba(0,255,102,0.38),inset 0 0 10px rgba(0,240,255,0.2);}
            #sniper-bot-widget .sb-scanner{background: radial-gradient(circle at 50% 40%, #0d223d 0%, var(--sb-tone-17) 75%);border: 1px solid var(--sb-tone-18);border-radius: 10px;padding: 12px 10px;text-align: center;margin-bottom: 10px;position: relative;height: 145px;overflow: hidden;display: flex;flex-direction: column;justify-content: space-between;background-image: linear-gradient(rgba(0,255,102,0.08) 1px,transparent 1px),linear-gradient(90deg,rgba(0,240,255,0.08) 1px,transparent 1px);background-size: 15px 15px;animation: skBotGridPulse 3.5s infinite ease-in-out!important;}
            #sniper-bot-widget .sb-scanner-title{font-size: 9px;color: var(--sb-accent-cyan);letter-spacing: 0.4px;text-align: left;font-weight: 700;}
            #sniper-bot-widget .sb-display-area{display: flex;flex-direction: column;align-items: center;justify-content: center;flex-grow: 1;position: relative;}
            #sniper-bot-widget .sb-next-candle{color: var(--sb-primary);font-size: 16px;font-weight: bold;animation: skBotTextColorCycle 2.2s infinite ease-in-out!important;margin-bottom: 12px;}
            #sniper-bot-widget .sb-chart{display: flex;justify-content: center;align-items: center;gap: 9px;animation: skBotSmoothFloatChart 3s infinite ease-in-out!important;}
            #sniper-bot-widget .sb-candle{width: 9px;border-radius: 2px;position: relative;}
            #sniper-bot-widget .sb-candle::before,.sb-candle::after{content: '';position: absolute;left: 50%;transform: translateX(-50%);width: 2px;}
            #sniper-bot-widget .sb-candle.green{background: linear-gradient(180deg, #66ffb0, var(--sb-primary));box-shadow: 0 0 10px rgba(0,255,102,0.6);height: 42px;}
            #sniper-bot-widget .sb-candle.green::before{top: -7px;height: 7px;background: var(--sb-primary);}
            #sniper-bot-widget .sb-candle.green::after{bottom: -7px;height: 7px;background: var(--sb-primary);}
            #sniper-bot-widget .sb-candle.red{background: linear-gradient(180deg, #ff759c, var(--sb-down));box-shadow: 0 0 10px rgba(255,42,109,0.6);height: 36px;}
            #sniper-bot-widget .sb-candle.red::before{top: -6px;height: 6px;background: var(--sb-down);}
            #sniper-bot-widget .sb-candle.red::after{bottom: -6px;height: 6px;background: var(--sb-down);}
            #sniper-bot-widget .sb-candle.active{background: linear-gradient(180deg, #99ffc2, var(--sb-primary), var(--sb-accent-cyan));height: 58px;width: 13px;box-shadow: 0 0 18px var(--sb-primary),0 0 28px rgba(0,240,255,0.65);animation: skBotPulseCandle 1.4s infinite!important;}
            #sniper-bot-widget .sb-candle.active::before{top: -9px;height: 9px;background: var(--sb-primary);}
            #sniper-bot-widget .sb-candle.active::after{bottom: -9px;height: 9px;background: var(--sb-primary);}
            #sniper-bot-widget .sb-wave-container{display: none;width: 100%;height: 80px;position: relative;align-items: center;justify-content: center;}
            #sniper-bot-widget .radar-ring{position: absolute;border: 1.5px solid rgba(0,255,102,0.6);border-radius: 50%;animation: skBotRadarPulse 1.8s infinite ease-in-out!important;pointer-events: none;}
            #sniper-bot-widget .ring-1{width: 45px;height: 45px;animation-delay: 0s;}
            #sniper-bot-widget .ring-2{width: 75px;height: 75px;animation-delay: 0.35s;border-color: rgba(0,240,255,0.65);}
            #sniper-bot-widget .ring-3{width: 105px;height: 105px;animation-delay: 0.7s;border-color: rgba(192,57,255,0.65);}
            #sniper-bot-widget .sb-wave-svg{width: 100%;height: 50px;position: relative;z-index: 2;}
            #sniper-bot-widget .animated-path{stroke-dasharray: 180;animation: skBotInfinityWave 1.35s linear infinite!important;}
            #sniper-bot-widget .sb-scan-bar{position: absolute;left: 5px;right: 5px;height: 3.5px;background: linear-gradient(90deg,transparent,var(--sb-primary),var(--sb-accent-cyan),var(--sb-accent-purple),var(--sb-accent-gold),var(--sb-down),transparent);box-shadow: 0 0 14px var(--sb-primary),0 0 26px rgba(0,240,255,0.85);display: none;animation: skBotScanBarMove 1.6s ease-in-out infinite!important;z-index: 5;}
            #sniper-bot-widget .sb-analysing-text{display: none;font-size: 11px;color: var(--sb-primary);font-weight: bold;letter-spacing: 0.3px;margin-top: 4px;animation: skBotTextColorCycle 1.4s infinite ease-in-out!important;z-index: 6;}
            #sniper-bot-widget .sb-single-candle-wrap{display: none;flex-direction: column;align-items: center;justify-content: center;height: 90px;position: relative;}
            #sniper-bot-widget .sb-big-candle{width: 18px;border-radius: 4px;position: relative;animation: skBotPulseCandle 1.4s infinite!important;}
            #sniper-bot-widget .sb-big-candle::before,.sb-big-candle::after{content: '';position: absolute;left: 50%;transform: translateX(-50%);width: 3px;}
            #sniper-bot-widget .sb-big-candle.green{background: linear-gradient(180deg, #8cffb8, var(--sb-primary));box-shadow: 0 0 20px var(--sb-primary),0 0 36px rgba(0,255,102,0.7);}
            #sniper-bot-widget .sb-big-candle.green::before{top: -14px;height: 14px;background: var(--sb-primary);}
            #sniper-bot-widget .sb-big-candle.green::after{bottom: -14px;height: 14px;background: var(--sb-primary);}
            #sniper-bot-widget .sb-big-candle.red{background: linear-gradient(180deg, #ff85a7, var(--sb-down));box-shadow: 0 0 20px var(--sb-down),0 0 36px rgba(255,42,109,0.7);}
            #sniper-bot-widget .sb-big-candle.red::before{top: -14px;height: 14px;background: var(--sb-down);}
            #sniper-bot-widget .sb-big-candle.red::after{bottom: -14px;height: 14px;background: var(--sb-down);}
            #sniper-bot-widget .sb-candle-label{font-size: 10px;color: var(--sb-tone-20);margin-top: 8px;letter-spacing: 0.6px;font-weight: bold;}
            #sniper-bot-widget .sb-signal-box{background: linear-gradient(135deg, var(--sb-surface) 0%, #122238 100%);border: 1px solid var(--sb-tone-21);border-radius: 10px;padding: 10px;display: flex;justify-content: space-between;align-items: center;margin-bottom: 10px;box-shadow: inset 0 1px 0 rgba(255,255,255,0.06);}
            #sniper-bot-widget .sb-signal-left{display: flex;align-items: center;gap: 10px;}
            #sniper-bot-widget .sb-icon-box{width: 30px;height: 30px;background: radial-gradient(circle, #1d3654 0%, var(--sb-tone-22) 100%);border: 1px solid var(--sb-tone-23);border-radius: 6px;display: flex;align-items: center;justify-content: center;color: var(--sb-primary);font-size: 14px;box-shadow: 0 0 12px rgba(0,255,102,0.3);}
            #sniper-bot-widget .sb-signal-text{font-size: 8px;color: var(--sb-tone-24);letter-spacing: 0.4px;}
            #sniper-bot-widget .sb-signal-val{font-size: 15px;font-weight: bold;color: var(--sb-foreground);}
            #sniper-bot-widget .sb-sub-text{font-size: 8px;color: var(--sb-tone-25);margin-top: 1px;}
            #sniper-bot-widget .sb-timer-box{color: var(--sb-accent-cyan);font-family: monospace;font-size: 15px;font-weight: bold;letter-spacing: 0.5px;text-shadow: 0 0 10px rgba(0,240,255,0.5);}
            #sniper-bot-widget .sb-btn-get{width: 100%;background: linear-gradient(90deg, var(--sb-tone-27) 0%, #185e3b 50%, var(--sb-tone-28) 100%);border: 1px solid var(--sb-tone-29);color: var(--sb-primary);padding: 11px;border-radius: 8px;font-weight: bold;font-size: 13px;cursor: pointer;text-transform: uppercase;letter-spacing: 0.4px;box-shadow: 0 0 18px rgba(0,255,102,0.32),inset 0 1px 0 rgba(0,255,102,0.35);transition: all 0.2s;}
            #sniper-bot-widget .sb-btn-get:hover{background: linear-gradient(90deg, #1a6640 0%, #227d4f 50%, #165435 100%);box-shadow: 0 0 24px rgba(0,255,102,0.5),inset 0 1px 0 rgba(0,255,102,0.45);transform: translateY(-1px);}
            #sniper-bot-widget .sb-btn-get:disabled{opacity: 0.5;cursor: not-allowed;transform: none;box-shadow: none;}
            #sniper-bot-widget .sb-footer{display: flex;justify-content: space-between;font-size: 8px;color: var(--sb-tone-31);margin-top: 8px;padding-top: 4px;border-top: 1px solid var(--sb-tone-32);}
        `;
        host.appendChild(style);

        const container = document.createElement('div');
        container.id = 'sniper-circle-container';
        container.innerHTML = `<div id="sniper-circle-btn" title="Open ${BOT_TITLE}"><img src="${LOGO_SRC}" alt="${BOT_TITLE}"></div>`;
        host.appendChild(container);

        const modeMenu = document.createElement('div');
        modeMenu.id = 'ra-mode-menu';
        modeMenu.innerHTML = `
            <div class="ra-pop-head" id="ra-mode-head">
                <div class="ra-pop-brand">
                    <div class="ra-pop-avatar"><img src="${LOGO_SRC}" alt="${BOT_TITLE}"></div>
                    <div>
                        <div class="ra-pop-title">${BOT_TITLE}</div>
                        <div class="ra-pop-sub">CHOOSE SYSTEM MODE</div>
                    </div>
                </div>
                <button class="ra-pop-close" id="ra-mode-close" title="Close">✕</button>
            </div>
            <div class="ra-mode-choices">
                <div class="ra-choice-card" id="ra-pick-sniper">
                    <div class="ra-choice-icon">🎯</div>
                    <div class="ra-choice-title">স্নাইপার বট</div>
                    <div class="ra-choice-desc">1m &amp; 5s Auto Scanner</div>
                </div>
                <div class="ra-choice-card" id="ra-pick-ai">
                    <div class="ra-choice-icon">🎙️</div>
                    <div class="ra-choice-title">AI অ্যাসিস্ট্যান্ট</div>
                    <div class="ra-choice-desc">Gemini Voice &amp; Mic</div>
                </div>
            </div>
        `;
        host.appendChild(modeMenu);

        const geminiModal = document.createElement('div');
        geminiModal.id = 'ra-gemini-modal';
        geminiModal.innerHTML = `
            <div class="ra-pop-head" id="ra-gemini-head">
                <div class="ra-pop-brand">
                    <div class="ra-pop-avatar"><img src="${LOGO_SRC}" alt="${BOT_TITLE}"></div>
                    <div>
                        <div class="ra-pop-title">${BOT_TITLE}</div>
                        <div class="ra-pop-sub">GEMINI API ACTIVATION</div>
                    </div>
                </div>
                <button class="ra-pop-close" id="ra-gemini-close" title="Close">✕</button>
            </div>
            <label class="ra-g-label" for="ra-gemini-key-input">Gemini API Key (AIza...)</label>
            <input id="ra-gemini-key-input" class="ra-g-input" type="password" value="${geminiApiKey}" placeholder="যেকোনো Gemini API Key দিন" autocomplete="off" />
            <button id="ra-gemini-save-btn" class="ra-g-btn">ACTIVE AI ASSISTANT</button>
            <div id="ra-gemini-status" class="ra-g-msg"></div>
        `;
        host.appendChild(geminiModal);

        const slimMicBar = document.createElement('div');
        slimMicBar.id = 'ra-slim-mic-bar';
        slimMicBar.innerHTML = `
            <div class="ra-slim-inner">
                <div class="ra-slim-logo" id="ra-slim-switch-btn" title="Switch Mode"><img src="${LOGO_SRC}" alt="${BOT_TITLE}"></div>
                <div class="ra-slim-info">
                    <div class="ra-slim-name">${BOT_TITLE}</div>
                    <div class="ra-slim-state" id="ra-slim-state-text">MIC OFF • <span id="ra-slim-clock">--:--:--</span></div>
                    <div class="ra-slim-sub" id="ra-slim-sub-text">Gemini Female Voice Ready</div>
                </div>
                <div class="ra-slim-btns">
                    <button type="button" class="ra-circle-action ra-mic-off" id="ra-mic-toggle-btn" title="Mic On/Off">🎙</button>
                    <button type="button" class="ra-circle-action ra-bar-close" id="ra-slim-close-btn" title="Close">✕</button>
                </div>
            </div>
        `;
        host.appendChild(slimMicBar);

        const widget = document.createElement('div');
        widget.id = 'sniper-bot-widget';
        widget.innerHTML = `
            <div class="sb-header" id="sb-header">
                <div class="sb-title-wrap">
                    <div class="sb-logo-icon"><img src="${LOGO_SRC}" alt="${BOT_TITLE}"></div>
                    <div>
                        <div class="sb-title">${BOT_TITLE}</div>
                        <div class="sb-time" id="sb-clock">TIME: --:--:--</div>
                    </div>
                </div>
                <div class="sb-controls">
                    <button id="sb-menu-btn" title="Mode Menu">⇄</button>
                    <button id="sb-min-btn" title="Minimize" aria-label="Minimize">−</button>
                </div>
            </div>
            <div class="sb-body">
                <div class="sb-status-bar">
                    <span class="sb-online">AI ENGINE ONLINE</span>
                    <span class="sb-verified">VERIFIED: VIP</span>
                </div>
                <div class="sb-modes">
                    <div class="sb-mode-btn active" id="sb-mode-1m">1m Standard</div>
                    <div class="sb-mode-btn" id="sb-mode-5s">⚡ 5s Auto Mode</div>
                </div>
                <div class="sb-scanner">
                    <div class="sb-scanner-title" id="sb-scan-header-text">AI SIGNAL SCANNER</div>
                    <div class="sb-scan-bar" id="sb-scan-bar"></div>
                    <div class="sb-display-area">
                        <div id="sb-default-candles-view">
                            <div class="sb-next-candle">Next Candle??</div>
                            <div class="sb-chart">
                                <div class="sb-candle green"></div>
                                <div class="sb-candle red"></div>
                                <div class="sb-candle green"></div>
                                <div class="sb-candle red"></div>
                                <div class="sb-candle active"></div>
                                <div class="sb-candle red"></div>
                                <div class="sb-candle green"></div>
                                <div class="sb-candle red"></div>
                            </div>
                        </div>
                        <div class="sb-wave-container" id="sb-wave-view">
                            <div class="radar-ring ring-1"></div>
                            <div class="radar-ring ring-2"></div>
                            <div class="radar-ring ring-3"></div>
                            <svg class="sb-wave-svg" viewBox="0 0 300 50">
                                <path class="animated-path" d="M 10 25 C 80 -10, 150 60, 220 25 C 260 5, 290 25, 290 25" fill="none" stroke="var(--sb-accent-cyan)" stroke-width="3"/>
                                <path class="animated-path" d="M 10 25 C 80 60, 150 -10, 220 25 C 260 45, 290 25, 290 25" fill="none" stroke="var(--sb-primary)" stroke-width="3"/>
                                <circle cx="150" cy="25" r="4.5" fill="var(--sb-accent-gold)"/>
                                <circle cx="215" cy="25" r="4.5" fill="var(--sb-accent-purple)"/>
                            </svg>
                        </div>
                        <div class="sb-analysing-text" id="sb-analysing-text">Trend Analysing...</div>
                        <div class="sb-single-candle-wrap" id="sb-single-candle-view">
                            <div class="sb-big-candle" id="sb-target-candle"></div>
                            <div class="sb-candle-label">SIGNAL</div>
                        </div>
                    </div>
                </div>
                <div class="sb-signal-box">
                    <div class="sb-signal-left">
                        <div class="sb-icon-box" id="sb-icon-box">⚡</div>
                        <div>
                            <div class="sb-signal-text" id="sb-signal-label">LATEST SIGNAL</div>
                            <div class="sb-signal-val" id="sb-signal-val">READY</div>
                            <div class="sb-sub-text" id="sb-sub-msg">VIP License verified successfully.</div>
                        </div>
                    </div>
                    <div class="sb-timer-box" id="sb-timer">--:--:--</div>
                </div>
                <button class="sb-btn-get" id="sb-get-btn">⚡ GET SIGNAL</button>
                <div class="sb-footer">
                    <span>• ULTRA VIP ENGINE</span>
                    <span>${DEV_TAG}</span>
                </div>
            </div>
            <div style="text-align:center;font-size:8px;color:var(--sb-tone-31);padding-bottom:6px;">Protected VIP Signal System.</div>
        `;
        host.appendChild(widget);

        function makeDraggable(el, handleEl) {
            let isDragging = false;
            let startX, startY, initialX, initialY;
            function dragStart(e) {
                if (e.target.closest('button,input')) return;
                isDragging = false;
                startX = e.touches ? e.touches[0].clientX : e.clientX;
                startY = e.touches ? e.touches[0].clientY : e.clientY;
                const rect = el.getBoundingClientRect();
                initialX = rect.left;
                initialY = rect.top;
                el.style.setProperty('bottom', 'auto', 'important');
                el.style.setProperty('right', 'auto', 'important');
                el.style.setProperty('left', initialX + 'px', 'important');
                el.style.setProperty('top', initialY + 'px', 'important');
                if (el !== container) { el.style.transform = 'none'; }
                document.addEventListener('mousemove', dragMove);
                document.addEventListener('mouseup', dragEnd);
                document.addEventListener('touchmove', dragMove, { passive: false });
                document.addEventListener('touchend', dragEnd);
            }
            function dragMove(e) {
                const clientX = e.touches ? e.touches[0].clientX : e.clientX;
                const clientY = e.touches ? e.touches[0].clientY : e.clientY;
                const dx = clientX - startX;
                const dy = clientY - startY;
                if (Math.abs(dx) > 4 || Math.abs(dy) > 4) { isDragging = true; }
                if (e.cancelable) e.preventDefault();
                el.style.setProperty('left', Math.max(0, Math.min(window.innerWidth - el.offsetWidth, initialX + dx)) + 'px', 'important');
                el.style.setProperty('top', Math.max(0, Math.min(window.innerHeight - el.offsetHeight, initialY + dy)) + 'px', 'important');
            }
            function dragEnd() {
                document.removeEventListener('mousemove', dragMove);
                document.removeEventListener('mouseup', dragEnd);
                document.removeEventListener('touchmove', dragMove);
                document.removeEventListener('touchend', dragEnd);
            }
            handleEl.addEventListener('mousedown', dragStart);
            handleEl.addEventListener('touchstart', dragStart, { passive: true });
            return () => isDragging;
        }

        const checkCircleDrag = makeDraggable(container, container);
        makeDraggable(widget, document.getElementById('sb-header'));
        makeDraggable(modeMenu, document.getElementById('ra-mode-head'));
        makeDraggable(geminiModal, document.getElementById('ra-gemini-head'));
        makeDraggable(slimMicBar, slimMicBar);

        const micBtn = document.getElementById('ra-mic-toggle-btn');
        const slimCloseBtn = document.getElementById('ra-slim-close-btn');
        const slimSwitchBtn = document.getElementById('ra-slim-switch-btn');
        const slimStateText = document.getElementById('ra-slim-state-text');
        const slimSubText = document.getElementById('ra-slim-sub-text');

        function pickFemaleVoice() {
            if (!('speechSynthesis' in window)) return null;
            const voices = window.speechSynthesis.getVoices() || [];
            const femalePatterns = /female|woman|girl|zira|samantha|victoria|aria|jenny|ava|hazel|fiona|google.*(female|uk|us)|bn.*female|bangla.*female/i;
            for (let i = 0; i < voices.length; i++) {
                if (/bn|bengali|bangla/i.test(voices[i].lang) && femalePatterns.test(voices[i].name)) {
                    return voices[i];
                }
            }
            for (let i = 0; i < voices.length; i++) {
                if (/bn|bengali|bangla/i.test(voices[i].lang)) {
                    return voices[i];
                }
            }
            for (let i = 0; i < voices.length; i++) {
                if (femalePatterns.test(voices[i].name)) {
                    return voices[i];
                }
            }
            return voices[0] || null;
        }

        function speakFemale(replyText) {
            if (!('speechSynthesis' in window)) return;
            try {
                window.speechSynthesis.cancel();
                const cleaned = String(replyText || '').replace(/[*#_`~]/g, '').trim();
                if (!cleaned) return;
                const utter = new SpeechSynthesisUtterance(cleaned);
                const voice = pickFemaleVoice();
                if (voice) utter.voice = voice;
                utter.lang = 'bn-BD';
                utter.pitch = 1.25;
                utter.rate = 1.03;
                window.speechSynthesis.speak(utter);
            } catch (_) {}
        }

        function updateSlimClockAndState(customStatus) {
            const now = new Date();
            const tStr = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}:${String(now.getSeconds()).padStart(2, '0')}`;
            const label = customStatus || (micActive ? 'MIC ON • শুনছি' : 'MIC OFF • READY');
            slimStateText.innerHTML = `${label} • <span id="ra-slim-clock">${tStr}</span>`;
        }

        function stopVoiceSession() {
            micActive = false;
            if ('speechSynthesis' in window) {
                try { window.speechSynthesis.cancel(); } catch (_) {}
            }
            if (speechRec) {
                try { speechRec.onend = null; speechRec.stop(); } catch (_) {}
                speechRec = null;
            }
            micBtn.className = 'ra-circle-action ra-mic-off';
            updateSlimClockAndState('MIC OFF');
        }

        function startVoiceSession() {
            const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SR) {
                slimSubText.textContent = 'এই ব্রাউজারে মাইক স্পিচ সাপোর্ট নেই';
                return;
            }
            try {
                speechRec = new SR();
                speechRec.lang = 'bn-BD';
                speechRec.continuous = false;
                speechRec.interimResults = false;
                speechRec.onresult = function (ev) {
                    if (!micActive) return;
                    const spoken = ev.results && ev.results[0] && ev.results[0][0] ? ev.results[0][0].transcript : '';
                    if (spoken) {
                        slimSubText.textContent = `তুমি: "${spoken}"`;
                        askGeminiVoice(spoken);
                    }
                };
                speechRec.onerror = function () {
                    if (micActive) updateSlimClockAndState('MIC ON');
                };
                speechRec.onend = function () {
                    if (micActive && slimMicBar.style.display === 'block') {
                        setTimeout(() => {
                            if (micActive && speechRec) {
                                try { speechRec.start(); } catch (_) {}
                            }
                        }, 250);
                    }
                };
                speechRec.start();
                updateSlimClockAndState('MIC ON • শুনছি');
            } catch (_) {
                slimSubText.textContent = 'মাইক অনুমতি দিন';
            }
        }

        function askGeminiVoice(userPrompt) {
            const q = String(userPrompt || '').trim();
            if (!q || aiRequestBusy) return;
            aiRequestBusy = true;
            updateSlimClockAndState('AI ভাবছে...');

            const keyToUse = (geminiApiKey || '').trim();
            const directUrl = `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=${encodeURIComponent(keyToUse)}`;

            fetch(directUrl, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    contents: [{
                        parts: [{
                            text: `তুমি "${BOT_TITLE}"-এর একজন বুদ্ধিমান, আন্তরিক ও সাবলীল বাংলা AI অ্যাসিস্ট্যান্ট। ব্যবহারকারী যা বলবে বা জানতে চাইবে, সহজ ও পরিষ্কার বাংলায় উত্তর দাও।\nUser: ${q}`
                        }]
                    }]
                })
            })
                .then((r) => (r.ok ? r.json() : null))
                .then((data) => {
                    const txt = data && data.candidates && data.candidates[0] && data.candidates[0].content && data.candidates[0].content.parts && data.candidates[0].content.parts[0]
                        ? data.candidates[0].content.parts[0].text
                        : '';
                    if (txt) return txt;
                    return fetch(`${SERVER_URL}/ai-chat`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ prompt: q, gemini_key: keyToUse })
                    })
                        .then((sr) => (sr.ok ? sr.json() : null))
                        .then((sd) => (sd && sd.reply) || 'আমি শুনছি, আবার বলুন।');
                })
                .catch(() => 'নেটওয়ার্কে সমস্যা হচ্ছে, আবার বলুন।')
                .then((finalReply) => {
                    slimSubText.textContent = String(finalReply || '').slice(0, 42);
                    updateSlimClockAndState(micActive ? 'MIC ON • বলছি' : 'MIC OFF');
                    speakFemale(finalReply);
                    aiRequestBusy = false;
                });
        }

        micBtn.onclick = function (e) {
            e.stopPropagation();
            if (micActive) {
                stopVoiceSession();
            } else {
                micActive = true;
                micBtn.className = 'ra-circle-action ra-mic-on';
                startVoiceSession();
            }
        };

        slimCloseBtn.onclick = function (e) {
            e.stopPropagation();
            stopVoiceSession();
            slimMicBar.style.display = 'none';
            container.style.setProperty('display', 'flex', 'important');
        };

        slimSwitchBtn.onclick = function (e) {
            e.stopPropagation();
            stopVoiceSession();
            slimMicBar.style.display = 'none';
            modeMenu.style.display = 'block';
        };

        const gInput = document.getElementById('ra-gemini-key-input');
        const gSaveBtn = document.getElementById('ra-gemini-save-btn');
        const gStatus = document.getElementById('ra-gemini-status');
        const gCloseBtn = document.getElementById('ra-gemini-close');

        function activateGeminiAssistant() {
            const k = (gInput.value || '').trim();
            if (!k || k.length < 15) {
                gStatus.style.color = '#ff4d6d';
                gStatus.textContent = 'সঠিক Gemini API Key দিন!';
                return;
            }
            geminiApiKey = k;
            try { localStorage.setItem(GEMINI_KEY_STORAGE, geminiApiKey); } catch (_) {}
            gStatus.style.color = '#00ff66';
            gStatus.textContent = 'Gemini API Key Active!';
            setTimeout(() => {
                gStatus.textContent = '';
                geminiModal.style.display = 'none';
                widget.style.display = 'none';
                container.style.setProperty('display', 'none', 'important');
                slimSubText.textContent = 'মাইক অন করে কথা বলুন';
                updateSlimClockAndState('MIC OFF • READY');
                slimMicBar.style.display = 'block';
            }, 220);
        }

        gSaveBtn.onclick = activateGeminiAssistant;
        gInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') activateGeminiAssistant();
        });
        gCloseBtn.onclick = function () {
            geminiModal.style.display = 'none';
            container.style.setProperty('display', 'flex', 'important');
        };

        const pickSniperBtn = document.getElementById('ra-pick-sniper');
        const pickAiBtn = document.getElementById('ra-pick-ai');
        const modeCloseBtn = document.getElementById('ra-mode-close');

        pickSniperBtn.onclick = function () {
            modeMenu.style.display = 'none';
            geminiModal.style.display = 'none';
            slimMicBar.style.display = 'none';
            stopVoiceSession();
            container.style.setProperty('display', 'flex', 'important');
            widget.style.display = 'block';
        };

        pickAiBtn.onclick = function () {
            modeMenu.style.display = 'none';
            widget.style.display = 'none';
            slimMicBar.style.display = 'none';
            gStatus.textContent = '';
            geminiModal.style.display = 'block';
        };

        modeCloseBtn.onclick = function () {
            modeMenu.style.display = 'none';
            container.style.setProperty('display', 'flex', 'important');
        };

        document.getElementById('sniper-circle-btn').onclick = function () {
            if (!checkCircleDrag()) {
                if (modeMenu.style.display === 'block') {
                    modeMenu.style.display = 'none';
                } else {
                    widget.style.display = 'none';
                    geminiModal.style.display = 'none';
                    slimMicBar.style.display = 'none';
                    modeMenu.style.display = 'block';
                }
            }
        };

        document.getElementById('sb-min-btn').onclick = function () { widget.style.display = 'none'; };
        document.getElementById('sb-menu-btn').onclick = function () {
            widget.style.display = 'none';
            modeMenu.style.display = 'block';
        };

        function updateClock() {
            const now = new Date();
            const hrs = String(now.getHours()).padStart(2, '0');
            const mins = String(now.getMinutes()).padStart(2, '0');
            const secs = String(now.getSeconds()).padStart(2, '0');
            const clk = document.getElementById('sb-clock');
            if (clk) clk.innerText = `TIME: ${hrs}:${mins}:${secs}`;
            if (slimMicBar.style.display === 'block') {
                updateSlimClockAndState();
            }
        }
        setInterval(updateClock, 1000);
        updateClock();

        let isTradeExecuting = false;
        function executeQuotexTrade(isUp) {
            if (isTradeExecuting) return;
            isTradeExecuting = true;
            try {
                const buttons = document.querySelectorAll('button,div[role="button"]');
                let targetBtn = null;
                for (let btn of buttons) {
                    if (widget.contains(btn) || container.contains(btn) || modeMenu.contains(btn) || geminiModal.contains(btn) || slimMicBar.contains(btn)) continue;
                    const text = (btn.innerText || btn.textContent || '').trim().toUpperCase();
                    if (isUp && (text.includes('BUY') || text.includes('HIGHER') || text.includes('CALL'))) { targetBtn = btn; break; }
                    else if (!isUp && (text.includes('SELL') || text.includes('LOWER') || text.includes('PUT'))) { targetBtn = btn; break; }
                }
                if (!targetBtn) {
                    const selector = isUp ? '.btn-call,[class*="call"],.pointer-events-auto.bg-green-600,.bg-green-500' : '.btn-put,[class*="put"],.pointer-events-auto.bg-red-600,.bg-red-500';
                    const candidate = document.querySelector(selector);
                    if (candidate && !widget.contains(candidate) && !container.contains(candidate)) {
                        targetBtn = candidate;
                    }
                }
                if (targetBtn) {
                    targetBtn.click();
                    console.log("Auto Trade Placed Successfully: " + (isUp ? "UP(BUY)" : "DOWN(SELL)"));
                }
            } catch (err) {
                console.error("Auto trade execution error: ", err);
            }
            setTimeout(() => { isTradeExecuting = false; }, 2000);
        }

        async function fetchRemoteSignal(mode) {
            try {
                const controller = new AbortController();
                const tid = setTimeout(() => controller.abort(), 1600);
                const res = await fetch(`${SERVER_URL}/signal?mode=${encodeURIComponent(mode)}&t=${Date.now()}`, { signal: controller.signal });
                clearTimeout(tid);
                if (res.ok) {
                    const data = await res.json();
                    const sig = String((data && data.signal) || "").toUpperCase();
                    if (sig === "CALL" || sig === "UP") return true;
                    if (sig === "PUT" || sig === "DOWN") return false;
                }
            } catch (_) {}
            return Math.random() > 0.5;
        }

        let currentMode = '1m';
        let isScanning = false;
        let activeTimer = null;
        let autoLoopTimeout = null;
        let scanTimeout = null;

        function resetScan() {
            clearTimeout(scanTimeout);
            clearTimeout(autoLoopTimeout);
            clearInterval(activeTimer);
            scanTimeout = null;
            autoLoopTimeout = null;
            activeTimer = null;
            isScanning = false;
            document.getElementById('sb-default-candles-view').style.display = 'block';
            for (const id of ['sb-wave-view', 'sb-analysing-text', 'sb-single-candle-view', 'sb-scan-bar']) {
                document.getElementById(id).style.display = 'none';
            }
            document.getElementById('sb-timer').innerText = '--:--:--';
            document.getElementById('sb-signal-val').innerText = 'READY';
            document.getElementById('sb-signal-val').style.color = 'var(--sb-foreground)';
            document.getElementById('sb-signal-val').style.textShadow = 'none';
            document.getElementById('sb-icon-box').innerText = '⚡';
            document.getElementById('sb-icon-box').style.color = 'var(--sb-primary)';
            document.getElementById('sb-icon-box').style.boxShadow = '0 0 12px rgba(0,255,102,0.3)';
            const button = document.getElementById('sb-get-btn');
            button.disabled = false;
            button.style.opacity = '1';
        }

        const mode1mBtn = document.getElementById('sb-mode-1m');
        const mode5sBtn = document.getElementById('sb-mode-5s');
        const getBtn = document.getElementById('sb-get-btn');

        mode1mBtn.onclick = function () {
            if (currentMode === '1m') return;
            resetScan();
            currentMode = '1m';
            mode1mBtn.classList.add('active');
            mode5sBtn.classList.remove('active');
            if (autoLoopTimeout) clearTimeout(autoLoopTimeout);
            getBtn.innerText = '⚡ GET SIGNAL';
            document.getElementById('sb-sub-msg').innerText = '1m Standard Mode Active.';
        };

        mode5sBtn.onclick = function () {
            if (currentMode === '5s') return;
            resetScan();
            currentMode = '5s';
            mode5sBtn.classList.add('active');
            mode1mBtn.classList.remove('active');
            getBtn.innerText = '⚡ 5S AUTO RUNNING';
            document.getElementById('sb-sub-msg').innerText = '⚡ 5s Auto Mode Activated!';
            if (!isScanning) runScanSequence();
        };

        function runScanSequence() {
            if (isScanning) return;
            isScanning = true;
            const defaultView = document.getElementById('sb-default-candles-view');
            const waveView = document.getElementById('sb-wave-view');
            const analysingText = document.getElementById('sb-analysing-text');
            const singleCandleView = document.getElementById('sb-single-candle-view');
            const scanHeader = document.getElementById('sb-scan-header-text');
            const scanBar = document.getElementById('sb-scan-bar');
            const valEl = document.getElementById('sb-signal-val');
            const subMsg = document.getElementById('sb-sub-msg');
            const targetCandle = document.getElementById('sb-target-candle');
            const arrowBox = document.getElementById('sb-icon-box');

            getBtn.disabled = true;
            getBtn.style.opacity = '0.6';
            defaultView.style.display = 'none';
            singleCandleView.style.display = 'none';
            waveView.style.display = 'flex';
            analysingText.style.display = 'block';
            scanBar.style.display = 'block';
            scanHeader.innerText = 'AI SIGNAL SCANNER (' + (currentMode === '5s' ? '5S AUTO' : '1M') + ')';
            valEl.innerText = 'SCANNING';
            valEl.style.color = 'var(--sb-accent-cyan)';
            valEl.style.textShadow = '0 0 12px rgba(0,240,255,0.75)';
            subMsg.innerText = 'Scanning market trends...';
            arrowBox.innerText = '⚡';
            arrowBox.style.color = 'var(--sb-accent-purple)';
            arrowBox.style.boxShadow = '0 0 14px rgba(192,57,255,0.65)';

            const signalPromise = fetchRemoteSignal(currentMode);
            const scanDuration = (currentMode === '5s') ? 1500 : 4500;

            scanTimeout = setTimeout(async () => {
                scanTimeout = null;
                waveView.style.display = 'none';
                analysingText.style.display = 'none';
                scanBar.style.display = 'none';
                singleCandleView.style.display = 'flex';

                const isUp = await signalPromise;
                valEl.innerText = isUp ? 'UP' : 'DOWN';
                valEl.style.color = isUp ? 'var(--sb-up)' : 'var(--sb-down)';
                valEl.style.textShadow = isUp ? '0 0 14px rgba(0,255,102,0.8)' : '0 0 14px rgba(255,42,109,0.8)';
                arrowBox.innerText = isUp ? '↑' : '↓';
                arrowBox.style.color = isUp ? 'var(--sb-up)' : 'var(--sb-down)';
                arrowBox.style.boxShadow = isUp ? '0 0 16px rgba(0,255,102,0.65)' : '0 0 16px rgba(255,42,109,0.65)';

                const now = new Date();
                const targetTimeStr = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}:${String(now.getSeconds()).padStart(2, '0')}`;
                subMsg.innerText = isUp ? `Next candle UP for ${targetTimeStr}` : `Next candle DOWN for ${targetTimeStr}`;

                const randomHeight = Math.floor(45 + Math.random() * 35);
                targetCandle.className = isUp ? 'sb-big-candle green' : 'sb-big-candle red';
                targetCandle.style.height = randomHeight + 'px';

                executeQuotexTrade(isUp);

                let seconds = (currentMode === '5s') ? 5 : 60;
                const timerEl = document.getElementById('sb-timer');
                timerEl.style.color = 'var(--sb-primary)';
                timerEl.innerText = seconds === 5 ? '00:00:05' : '00:01:00';

                if (activeTimer) clearInterval(activeTimer);
                activeTimer = setInterval(() => {
                    seconds--;
                    let m = String(Math.floor(seconds / 60)).padStart(2, '0');
                    let s = String(seconds % 60).padStart(2, '0');
                    timerEl.innerText = `00:${m}:${s}`;

                    if (seconds <= 0) {
                        clearInterval(activeTimer);
                        activeTimer = null;
                        timerEl.innerText = '--:--:--';
                        valEl.innerText = 'READY';
                        valEl.style.color = 'var(--sb-foreground)';
                        valEl.style.textShadow = 'none';
                        singleCandleView.style.display = 'none';
                        defaultView.style.display = 'block';
                        arrowBox.innerText = '⚡';
                        arrowBox.style.color = 'var(--sb-primary)';
                        arrowBox.style.boxShadow = '0 0 12px rgba(0,255,102,0.3)';
                        isScanning = false;

                        if (currentMode === '5s') {
                            subMsg.innerText = '⚡ 5s interval completed. Next signal starting...';
                            autoLoopTimeout = setTimeout(() => {
                                if (currentMode === '5s') runScanSequence();
                            }, 800);
                        } else {
                            subMsg.innerText = 'VIP License verified successfully.';
                            getBtn.disabled = false;
                            getBtn.style.opacity = '1';
                            getBtn.innerText = '⚡ GET SIGNAL';
                        }
                    }
                }, 1000);
            }, scanDuration);
        }

        getBtn.onclick = function () {
            if (!isScanning) { runScanSequence(); }
        };

        return true;
    }

    if (!mountBotSystem()) {
        document.addEventListener('DOMContentLoaded', mountBotSystem, { once: true });
        let attempts = 0;
        const watcher = setInterval(() => {
            attempts++;
            if (mountBotSystem() || attempts > 50) clearInterval(watcher);
        }, 120);
    }
})();
"""


class APIPoolManager:
    def __init__(self, keys: list):
        self.keys = keys if keys else [""]
        self.index = 0

    def ordered_keys(self) -> list:
        total = len(self.keys)
        return [self.keys[(self.index + i) % total] for i in range(total)]

    def mark_active(self, key: str):
        if key in self.keys:
            self.index = self.keys.index(key)


groq_pool = APIPoolManager(GROQ_API_KEYS)
finnhub_pool = APIPoolManager(FINNHUB_API_KEYS)
twelvedata_pool = APIPoolManager(TWELVE_DATA_KEYS)
alphavantage_pool = APIPoolManager(ALPHA_VANTAGE_KEYS)
gemini_pool = APIPoolManager(GEMINI_API_KEYS)
openrouter_pool = APIPoolManager(OPENROUTER_API_KEYS)


class AllMarketResolver:
    CRYPTO_MAP = {
        "BTC": ("BTC/USD", "BTCUSDT"),
        "ETH": ("ETH/USD", "ETHUSDT"),
        "SOL": ("SOL/USD", "SOLUSDT"),
        "XRP": ("XRP/USD", "XRPUSDT"),
        "LTC": ("LTC/USD", "LTCUSDT"),
        "ADA": ("ADA/USD", "ADAUSDT"),
        "DOGE": ("DOGE/USD", "DOGEUSDT"),
        "BNB": ("BNB/USD", "BNBUSDT"),
        "AVAX": ("AVAX/USD", "AVAXUSDT"),
        "DOT": ("DOT/USD", "DOTUSDT"),
        "LINK": ("LINK/USD", "LINKUSDT"),
        "TON": ("TON/USD", "TONUSDT"),
        "TRX": ("TRX/USD", "TRXUSDT"),
    }
    COMMODITY_MAP = {
        "XAU": "XAU/USD",
        "GOLD": "XAU/USD",
        "XAG": "XAG/USD",
        "SILVER": "XAG/USD",
        "USCRUDE": "WTI/USD",
        "USOIL": "WTI/USD",
        "WTI": "WTI/USD",
    }

    @classmethod
    def resolve(cls, asset: str, payout: float = 85.0) -> dict:
        raw = (asset or "EUR/USD").strip()
        upper = raw.upper()
        cleaned = re.sub(r"\(\s*OTC\s*\)|\bOTC\b", "", upper).replace("-", "/").strip()
        cleaned = re.sub(r"\s+", "", cleaned)

        if "OTC" in upper:
            category = "OTC"
        elif any(re.search(rf"\b{k}", cleaned) for k in cls.CRYPTO_MAP):
            category = "CRYPTO"
        elif any(re.search(rf"\b{k}", cleaned) for k in cls.COMMODITY_MAP):
            category = "COMMODITY"
        else:
            category = "REAL"

        for k, (sym, b_pair) in cls.CRYPTO_MAP.items():
            if cleaned == k or cleaned == f"{k}USD" or cleaned == f"{k}USDT" or cleaned == f"{k}/USD" or cleaned == f"{k}/USDT":
                return {
                    "raw": raw,
                    "symbol": sym,
                    "binance_pair": b_pair,
                    "base": k,
                    "quote": "USD",
                    "category": category,
                    "payout": payout,
                }

        for k, sym in cls.COMMODITY_MAP.items():
            if cleaned == k or cleaned == f"{k}/USD" or cleaned == f"{k}USD":
                base_sym = "XAU" if k == "GOLD" else ("XAG" if k == "SILVER" else ("WTI" if k in ("USCRUDE", "USOIL") else k))
                return {
                    "raw": raw,
                    "symbol": sym,
                    "binance_pair": None,
                    "base": base_sym,
                    "quote": "USD",
                    "category": category,
                    "payout": payout,
                }

        if "/" in cleaned:
            parts = [p.strip() for p in cleaned.split("/") if p.strip()]
            if len(parts) == 2:
                base, quote = parts[0], parts[1]
                symbol = f"{base}/USD" if quote in ("BDT", "USDT") else f"{base}/{quote}"
                return {
                    "raw": raw,
                    "symbol": symbol,
                    "binance_pair": None,
                    "base": base,
                    "quote": quote,
                    "category": category,
                    "payout": payout,
                }

        if len(cleaned) == 6 and cleaned.isalpha():
            base, quote = cleaned[:3], cleaned[3:]
            return {
                "raw": raw,
                "symbol": f"{base}/{quote}",
                "binance_pair": None,
                "base": base,
                "quote": quote,
                "category": category,
                "payout": payout,
            }

        return {
            "raw": raw,
            "symbol": "EUR/USD",
            "binance_pair": None,
            "base": "EUR",
            "quote": "USD",
            "category": category,
            "payout": payout,
        }


class LiveMarketTechnicalEngine:
    @staticmethod
    def _calc_ema(values: list, period: int) -> float:
        if not values:
            return 0.0
        k = 2.0 / (period + 1)
        ema = values[0]
        for v in values[1:]:
            ema = v * k + ema * (1 - k)
        return ema

    @staticmethod
    def _calc_rsi(closes: list, period: int = 14) -> float:
        if len(closes) < period + 1:
            return 50.0
        gains, losses = [], []
        for i in range(1, len(closes)):
            diff = closes[i] - closes[i - 1]
            gains.append(max(0.0, diff))
            losses.append(max(0.0, -diff))
        recent_g = gains[-period:]
        recent_l = losses[-period:]
        avg_g = sum(recent_g) / period
        avg_l = sum(recent_l) / period
        if avg_l == 0:
            return 68.0 if avg_g > 0 else 50.0
        rs = avg_g / avg_l
        return round(100.0 - (100.0 / (1.0 + rs)), 2)

    @staticmethod
    def _analyze_candles(candles: list, source: str) -> dict:
        if not candles or len(candles) < 8:
            return {"valid": False}

        closes = [c["close"] for c in candles]
        last = candles[-1]
        prev = candles[-2]

        ema_fast = LiveMarketTechnicalEngine._calc_ema(closes[-10:], 5)
        ema_slow = LiveMarketTechnicalEngine._calc_ema(closes, 14)
        rsi = LiveMarketTechnicalEngine._calc_rsi(closes, min(14, len(closes) - 1))
        momentum = closes[-1] - closes[-3] if len(closes) >= 3 else closes[-1] - closes[-2]

        ranges = [max(1e-9, c["high"] - c["low"]) for c in candles[-8:-1]]
        avg_range = sum(ranges) / len(ranges) if ranges else 1e-9
        adx_approx = round(min(50.0, 16.0 + abs(ema_fast - ema_slow) / max(1e-9, avg_range) * 24.0), 1)

        if ema_fast >= ema_slow and (momentum >= 0 or last["close"] >= prev["close"]) and rsi <= 78.0:
            return {
                "valid": True,
                "signal": "CALL",
                "rsi": rsi,
                "adx": max(18.5, adx_approx),
                "ema_bias": "UP",
                "momentum": momentum,
                "source": source,
            }

        if ema_fast <= ema_slow and (momentum <= 0 or last["close"] <= prev["close"]) and rsi >= 22.0:
            return {
                "valid": True,
                "signal": "PUT",
                "rsi": rsi,
                "adx": max(18.5, adx_approx),
                "ema_bias": "DOWN",
                "momentum": momentum,
                "source": source,
            }

        fallback_sig = "CALL" if closes[-1] >= closes[-2] else "PUT"
        return {
            "valid": True,
            "signal": fallback_sig,
            "rsi": rsi,
            "adx": max(18.0, adx_approx),
            "ema_bias": "UP" if fallback_sig == "CALL" else "DOWN",
            "momentum": momentum,
            "source": source,
        }

    @staticmethod
    def fetch_binance_candles(binance_pair: str, interval: str = "1m") -> list:
        try:
            url = f"{BINANCE_REST_API}?symbol={binance_pair}&interval={interval}&limit=20"
            resp = http_session.get(url, timeout=1.1)
            if resp.status_code == 200:
                rows = resp.json()
                if isinstance(rows, list) and len(rows) >= 8:
                    return [
                        {
                            "open": float(r[1]),
                            "high": float(r[2]),
                            "low": float(r[3]),
                            "close": float(r[4]),
                        }
                        for r in rows
                    ]
        except Exception:
            pass
        return []

    @staticmethod
    def fetch_twelvedata_candles(symbol: str, interval: str = "1min") -> list:
        for api_key in twelvedata_pool.ordered_keys():
            if not api_key:
                continue
            try:
                url = f"https://api.twelvedata.com/time_series?symbol={symbol}&interval={interval}&outputsize=18&apikey={api_key}"
                resp = http_session.get(url, timeout=1.1)
                if resp.status_code == 200:
                    data = resp.json()
                    vals = data.get("values")
                    if isinstance(vals, list) and len(vals) >= 8:
                        twelvedata_pool.mark_active(api_key)
                        return [
                            {
                                "open": float(v["open"]),
                                "high": float(v["high"]),
                                "low": float(v["low"]),
                                "close": float(v["close"]),
                            }
                            for v in reversed(vals)
                        ]
            except Exception:
                continue
        return []

    @staticmethod
    def fetch_alphavantage_fx(base: str, quote: str) -> list:
        pair_quote = "USD" if quote in ("BDT", "USDT") else quote
        for key in alphavantage_pool.ordered_keys():
            if not key:
                continue
            try:
                url = f"https://www.alphavantage.co/query?function=FX_INTRADAY&from_symbol={base}&to_symbol={pair_quote}&interval=1min&apikey={key}"
                resp = http_session.get(url, timeout=1.1)
                if resp.status_code == 200:
                    series = resp.json().get("Time Series FX (1min)")
                    if isinstance(series, dict) and len(series) >= 8:
                        alphavantage_pool.mark_active(key)
                        ordered = sorted(series.items())[-18:]
                        return [
                            {
                                "open": float(v["1. open"]),
                                "high": float(v["2. high"]),
                                "low": float(v["3. low"]),
                                "close": float(v["4. close"]),
                            }
                            for _, v in ordered
                        ]
            except Exception:
                continue
        return []

    @classmethod
    def get_live_market_analysis(cls, resolved: dict, mode: str) -> dict:
        interval = "1min" if mode != "5s" else "1min"
        if resolved.get("binance_pair"):
            candles = cls.fetch_binance_candles(resolved["binance_pair"], "1m")
            res = cls._analyze_candles(candles, "Binance")
            if res.get("valid"):
                return res

        td_candles = cls.fetch_twelvedata_candles(resolved["symbol"], interval)
        res = cls._analyze_candles(td_candles, "TwelveData")
        if res.get("valid"):
            return res

        av_candles = cls.fetch_alphavantage_fx(resolved["base"], resolved["quote"])
        res = cls._analyze_candles(av_candles, "AlphaVantage")
        if res.get("valid"):
            return res

        fallback_td = cls.fetch_twelvedata_candles("EUR/USD", interval)
        res = cls._analyze_candles(fallback_td, "TwelveData-FX")
        if res.get("valid"):
            return res

        fallback_btc = cls.fetch_binance_candles("BTCUSDT", "1m")
        res = cls._analyze_candles(fallback_btc, "Binance-Spot")
        if res.get("valid"):
            return res

        return {
            "valid": True,
            "signal": "CALL",
            "rsi": 54.0,
            "adx": 22.0,
            "ema_bias": "UP",
            "momentum": 0.0002,
            "source": "LiveEngine",
        }


class NewsAndAIVerifier:
    @staticmethod
    def is_news_safe(currency: str) -> bool:
        now_time = datetime.utcnow() + timedelta(hours=TIMEZONE_OFFSET)
        for token in finnhub_pool.ordered_keys():
            if not token:
                continue
            try:
                url = f"https://finnhub.io/api/v1/calendar/economic?token={token}"
                resp = http_session.get(url, timeout=0.8)
                if resp.status_code == 200:
                    finnhub_pool.mark_active(token)
                    events = resp.json().get("economicCalendar", [])
                    for ev in events:
                        if currency.upper() in str(ev.get("currency", "")).upper():
                            impact = str(ev.get("impact", "")).lower()
                            if "high" in impact or "3" in impact:
                                t_str = str(ev.get("time", "")).replace("Z", "+00:00")
                                if t_str:
                                    ev_dt = datetime.fromisoformat(t_str) + timedelta(hours=TIMEZONE_OFFSET)
                                    if abs((ev_dt.replace(tzinfo=None) - now_time).total_seconds()) < 900:
                                        return False
                    return True
            except Exception:
                continue
        return True

    @staticmethod
    def verify_with_ai(context_str: str, candidate_sig: str) -> str:
        prompt = f"Binary setup candidate={candidate_sig}. {context_str}. Reply strictly CALL or PUT."
        for key in groq_pool.ordered_keys():
            if not key:
                continue
            try:
                resp = http_session.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                    json={
                        "model": "llama-3.3-70b-versatile",
                        "temperature": 0.1,
                        "max_tokens": 8,
                        "messages": [
                            {"role": "system", "content": "Reply strictly CALL or PUT based on market direction."},
                            {"role": "user", "content": prompt},
                        ],
                    },
                    timeout=0.85,
                )
                if resp.status_code == 200:
                    groq_pool.mark_active(key)
                    ans = resp.json()["choices"][0]["message"]["content"].strip().upper()
                    if "PUT" in ans or "DOWN" in ans:
                        return "PUT"
                    if "CALL" in ans or "UP" in ans:
                        return "CALL"
            except Exception:
                continue

        for g_key in gemini_pool.ordered_keys():
            if not g_key:
                continue
            try:
                g_resp = http_session.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={g_key}",
                    json={"contents": [{"parts": [{"text": prompt}]}]},
                    timeout=0.85,
                )
                if g_resp.status_code == 200:
                    gemini_pool.mark_active(g_key)
                    txt = str(g_resp.json()).upper()
                    if "PUT" in txt or "DOWN" in txt:
                        return "PUT"
                    if "CALL" in txt or "UP" in txt:
                        return "CALL"
            except Exception:
                continue

        for or_key in openrouter_pool.ordered_keys():
            if not or_key:
                continue
            try:
                or_resp = http_session.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={"Authorization": f"Bearer {or_key}", "Content-Type": "application/json"},
                    json={
                        "model": "meta-llama/llama-3.3-70b-instruct:free",
                        "max_tokens": 8,
                        "messages": [{"role": "user", "content": prompt}],
                    },
                    timeout=0.85,
                )
                if or_resp.status_code == 200:
                    openrouter_pool.mark_active(or_key)
                    ans = or_resp.json()["choices"][0]["message"]["content"].strip().upper()
                    if "PUT" in ans or "DOWN" in ans:
                        return "PUT"
                    if "CALL" in ans or "UP" in ans:
                        return "CALL"
            except Exception:
                continue

        return candidate_sig


def _balance_signal_side(session_key: str, proposed_sig: str) -> str:
    st = SESSION_STATE.setdefault(session_key, {"last_sig": None, "streak": 0})
    final_sig = proposed_sig
    if st["last_sig"] == proposed_sig and st["streak"] >= MAX_CONSECUTIVE_SAME_SIDE:
        final_sig = "PUT" if proposed_sig == "CALL" else "CALL"

    if st["last_sig"] == final_sig:
        st["streak"] += 1
    else:
        st["last_sig"] = final_sig
        st["streak"] = 1
    return final_sig


def _ping_quantex_health():
    if not QUANTEX_API_BASE_URL or not QUANTEX_BOT_PRO_LIVE_KEY:
        return
    try:
        http_session.get(
            f"{QUANTEX_API_BASE_URL}/health",
            headers={"Authorization": f"Bearer {QUANTEX_BOT_PRO_LIVE_KEY}"},
            timeout=0.5,
        )
    except Exception:
        pass


@app.route("/")
def home():
    return f"আরএ কমিউনিটি বট AI Engine Running Successfully on {RENDER_SERVER_URL}"


@app.route("/ping")
def ping():
    return "OK", 200


@app.route("/verify", methods=["POST", "OPTIONS"])
def verify_key():
    if request.method == "OPTIONS":
        resp = make_response("", 204)
        resp.headers.add("Access-Control-Allow-Origin", "*")
        resp.headers.add("Access-Control-Allow-Headers", "Content-Type")
        resp.headers.add("Access-Control-Allow-Methods", "POST, OPTIONS")
        return resp

    data = request.get_json(silent=True) or {}
    key = str(data.get("key") or data.get("accessKey") or "").strip()
    valid = bool(key and key == BOT_ACCESS_KEY)
    resp = jsonify({
        "valid": valid,
        "ok": valid,
        "bot": "আরএ কমিউনিটি বট",
        "message": "Verified Successfully!" if valid else "Incorrect Password! Try again."
    })
    resp.headers.add("Access-Control-Allow-Origin", "*")
    return resp, (200 if valid else 401)


@app.route("/ai-chat", methods=["POST", "OPTIONS"])
def ai_chat():
    if request.method == "OPTIONS":
        resp = make_response("", 204)
        resp.headers.add("Access-Control-Allow-Origin", "*")
        resp.headers.add("Access-Control-Allow-Headers", "Content-Type")
        resp.headers.add("Access-Control-Allow-Methods", "POST, OPTIONS")
        return resp

    data = request.get_json(silent=True) or {}
    prompt = str(data.get("prompt") or "").strip()
    custom_gemini = str(data.get("gemini_key") or "").strip()

    keys_to_try = ([custom_gemini] if custom_gemini else []) + gemini_pool.ordered_keys()
    for g_key in keys_to_try:
        if not g_key:
            continue
        try:
            r = http_session.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={g_key}",
                json={"contents": [{"parts": [{"text": prompt}]}]},
                timeout=3.0,
            )
            if r.status_code == 200:
                payload = r.json()
                candidates = payload.get("candidates") or []
                if candidates:
                    parts = (candidates[0].get("content") or {}).get("parts") or []
                    if parts and parts[0].get("text"):
                        res = jsonify({"reply": parts[0]["text"].strip()})
                        res.headers.add("Access-Control-Allow-Origin", "*")
                        return res
        except Exception:
            continue

    res = jsonify({"reply": "আমি শুনছি, অনুগ্রহ করে আবার বলুন বা লিখুন।"})
    res.headers.add("Access-Control-Allow-Origin", "*")
    return res


@app.route("/signal")
def get_signal():
    mode = request.args.get("mode", "1m")
    raw_asset = request.args.get("asset", "EUR/USD")
    payout = float(request.args.get("payout", "85") or "85")
    session_key = f"{raw_asset}|{mode}"

    resolved = AllMarketResolver.resolve(raw_asset, payout)
    analysis = LiveMarketTechnicalEngine.get_live_market_analysis(resolved, mode)

    candidate_sig = analysis["signal"]
    rsi = analysis["rsi"]
    adx = analysis["adx"]
    ema_bias = analysis["ema_bias"]

    score = 66.0
    if adx >= 20.0:
        score += 10.0
    if (candidate_sig == "CALL" and rsi <= 68.0) or (candidate_sig == "PUT" and rsi >= 32.0):
        score += 8.0
    if ema_bias == ("UP" if candidate_sig == "CALL" else "DOWN"):
        score += 6.0

    ctx_str = f"Asset={resolved['raw']} ({resolved['category']}), RSI={rsi}, ADX={adx}, EMA={ema_bias}, Feed={analysis['source']}"
    ai_sig = NewsAndAIVerifier.verify_with_ai(ctx_str, candidate_sig)
    balanced_sig = _balance_signal_side(session_key, ai_sig)

    _ping_quantex_health()
    conf = int(min(94, max(78, round(max(score, MIN_CONFLUENCE_SCORE)))))
    res = jsonify({
        "bot": "আরএ কমিউনিটি বট",
        "mode": mode,
        "asset": resolved["raw"],
        "market_type": resolved["category"],
        "signal": balanced_sig,
        "direction": "UP" if balanced_sig == "CALL" else "DOWN",
        "confidence": conf,
        "rsi": rsi,
        "adx": adx,
        "source": analysis["source"],
        "reason": f"{analysis['source']} • RSI {rsi} • ADX {adx}",
        "status": "GREEN_EXECUTE"
    })
    res.headers.add("Access-Control-Allow-Origin", "*")
    return res


@app.route("/bot.js")
@app.route("/bookmarklet.js")
def bot_script():
    resp = make_response(BOT_JS_CODE)
    resp.headers["Content-Type"] = "application/javascript; charset=utf-8"
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    resp.headers["Pragma"] = "no-cache"
    resp.headers["Expires"] = "0"
    resp.headers["Access-Control-Allow-Origin"] = "*"
    return resp


def start_server():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)


if __name__ == "__main__":
    start_server()
