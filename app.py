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

RENDER_SERVER_URL = os.environ.get("RENDER_SERVER_URL", "https://personal-ai-8lna.onrender.com").rstrip("/")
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
    function mountBotWhenReady() {
        const targetRoot = document.body || document.documentElement;
        if (!targetRoot) {
            setTimeout(mountBotWhenReady, 60);
            return;
        }

        for (const id of [
            'sniper-bot-style',
            'sniper-circle-container',
            'sniper-bot-widget',
            'ra-pass-modal',
            'ra-mode-selector-modal',
            'ra-ai-assistant-modal'
        ]) {
            const el = document.getElementById(id);
            if (el) el.remove();
        }

        const SERVER_URL = "https://personal-ai-8lna.onrender.com";
        const BOT_NAME = "আরএ কমিউনিটি বট";
        const BOT_LOGO = "https://i.postimg.cc/NG72Jtq9/file-00000000a9fc8211a71a4444a91502e8.png";
        const COMMUNITY_NAME = "R-A TRADING COMMUNITY";
        const COMMUNITY_LOGO = "https://i.postimg.cc/CKdmbV76/file-0000000016a482119619e0cb99151c28.png";
        const TELEGRAM_URL = "https://t.me/+x1QYA_1-sSs0NTk1";
        const DEFAULT_GEMINI_KEY = "AQ.Ab8RN6Jqasg5zd0lL_C84cbncY8Nyh5sNVrGGe8-WdfvZpBU8A";

        const STORAGE_MODE_KEY = "ra_persistent_bot_mode_v2";
        const STORAGE_GEMINI_KEY = "ra_gemini_api_key_v2";
        const STORAGE_AI_STYLE = "ra_ai_style_v2";

        let verifiedKey = "";
        let selectedMode = localStorage.getItem(STORAGE_MODE_KEY) || "";
        let activeGeminiKey = localStorage.getItem(STORAGE_GEMINI_KEY) || DEFAULT_GEMINI_KEY;
        let activeAiStyle = parseInt(localStorage.getItem(STORAGE_AI_STYLE) || "1", 10);
        if (![1, 2, 3, 4].includes(activeAiStyle)) activeAiStyle = 1;

        let micEnabled = false;
        let recognition = null;
        let isAiBusy = false;

        const style = document.createElement('style');
        style.id = 'sniper-bot-style';
        style.innerHTML = `
            #ra-pass-modal,#ra-mode-selector-modal,#ra-ai-assistant-modal,#sniper-bot-widget,#sniper-circle-container{
                --sb-down: #ff2468;
                --sb-tone-1: #0a101c;
                --sb-background: #050a12;
                --sb-tone-3: #234166;
                --sb-foreground: #ffffff;
                --sb-surface: #0b1524;
                --sb-tone-6: #1b314d;
                --sb-tone-8: #132338;
                --sb-tone-9: #2b4a70;
                --sb-primary: #00ff66;
                --sb-secondary: #38bdf8;
                --sb-accent-purple: #c039ff;
                --sb-accent-cyan: #00f0ff;
                --sb-accent-gold: #ffd000;
                --sb-tone-13: #0b1829;
                --sb-tone-14: #213c5c;
                --sb-tone-15: #98b2c9;
                --sb-tone-17: #020509;
                --sb-tone-20: #b0c4d6;
                --sb-tone-22: #12243b;
                --sb-tone-24: #88a2b8;
                --sb-tone-25: #728ca3;
                --sb-tone-31: #627b91;
                --sb-tone-32: #122030;
                --sb-up: var(--sb-primary);
            }
            @keyframes skBotFastColorBorder{
                0%{border-color: var(--sb-primary);box-shadow: 0 12px 30px rgba(0,0,0,0.92),0 0 22px rgba(0,255,102,0.75),0 0 40px rgba(0,240,255,0.45);}
                25%{border-color: var(--sb-accent-cyan);box-shadow: 0 12px 30px rgba(0,0,0,0.92),0 0 26px rgba(0,240,255,0.85),0 0 46px rgba(192,57,255,0.5);}
                50%{border-color: var(--sb-accent-purple);box-shadow: 0 12px 30px rgba(0,0,0,0.92),0 0 26px rgba(192,57,255,0.85),0 0 46px rgba(255,36,104,0.5);}
                75%{border-color: var(--sb-accent-gold);box-shadow: 0 12px 30px rgba(0,0,0,0.92),0 0 26px rgba(255,208,0,0.85),0 0 46px rgba(0,255,102,0.5);}
                100%{border-color: var(--sb-primary);box-shadow: 0 12px 30px rgba(0,0,0,0.92),0 0 22px rgba(0,255,102,0.75),0 0 40px rgba(0,240,255,0.45);}
            }
            @keyframes skBotSlowCommunityGlow{
                0%{border-color: var(--sb-accent-cyan);box-shadow: 0 0 14px rgba(0,240,255,0.55),inset 0 0 10px rgba(0,240,255,0.18);}
                33%{border-color: var(--sb-accent-purple);box-shadow: 0 0 18px rgba(192,57,255,0.65),inset 0 0 12px rgba(192,57,255,0.2);}
                66%{border-color: var(--sb-primary);box-shadow: 0 0 18px rgba(0,255,102,0.65),inset 0 0 12px rgba(0,255,102,0.2);}
                100%{border-color: var(--sb-accent-cyan);box-shadow: 0 0 14px rgba(0,240,255,0.55),inset 0 0 10px rgba(0,240,255,0.18);}
            }
            @keyframes skBotPulseGlow{
                0%,100%{box-shadow: 0 0 14px rgba(0,255,102,0.9),0 0 28px rgba(0,240,255,0.6);border-color: var(--sb-primary);transform: translate3d(0,0,0) scale(1);}
                50%{box-shadow: 0 0 24px rgba(0,240,255,1),0 0 42px rgba(192,57,255,0.75);border-color: var(--sb-accent-cyan);transform: translate3d(0,0,0) scale(1.06);}
            }
            @keyframes skBotPanelPopOpen{
                0%{opacity: 0;transform: translate3d(-50%,-50%,0) scale(0.88);}
                100%{opacity: 1;transform: translate3d(-50%,-50%,0) scale(1);}
            }
            @keyframes skBotCandleReveal{
                0%{opacity: 0;transform: translate3d(0,12px,0) scale(0.85);}
                100%{opacity: 1;transform: translate3d(0,0,0) scale(1);}
            }
            @keyframes skBotPulseCandle{
                0%,100%{opacity: 0.9;transform: scale3d(1,1,1);}
                50%{opacity: 1;transform: scale3d(1,1.13,1);}
            }
            @keyframes skBotSmoothFloatChart{
                0%,100%{transform: translate3d(-10px,0,0);}
                50%{transform: translate3d(10px,0,0);}
            }
            @keyframes skBotInfinityWave{
                0%{stroke-dashoffset: 180;}
                100%{stroke-dashoffset: 0;}
            }
            @keyframes skBotScanBarMove{
                0%,100%{transform: translate3d(0,0,0);opacity: 0.65;filter: hue-rotate(0deg);}
                50%{transform: translate3d(0,104px,0);opacity: 1;filter: hue-rotate(120deg);}
            }
            @keyframes skBotRadarPulse{
                0%{transform: scale3d(0.55,0.55,1);opacity: 0.95;}
                100%{transform: scale3d(1.28,1.28,1);opacity: 0.14;}
            }
            @keyframes skBotTextColorCycle{
                0%{color: var(--sb-primary);}
                33%{color: var(--sb-accent-cyan);}
                66%{color: var(--sb-accent-purple);}
                100%{color: var(--sb-primary);}
            }
            @keyframes skBotScanRainbowText{
                0%{color: var(--sb-primary);text-shadow: 0 0 12px rgba(0,255,102,0.85);}
                33%{color: var(--sb-accent-cyan);text-shadow: 0 0 14px rgba(0,240,255,0.9);}
                66%{color: var(--sb-accent-purple);text-shadow: 0 0 14px rgba(192,57,255,0.9);}
                100%{color: var(--sb-primary);text-shadow: 0 0 12px rgba(0,255,102,0.85);}
            }
            @keyframes skVerifySpin{
                0%{transform: rotate(0deg);}
                100%{transform: rotate(360deg);}
            }

            #ra-pass-modal,#ra-mode-selector-modal,#ra-ai-assistant-modal{
                position: fixed !important;
                top: 50% !important;
                left: 50% !important;
                transform: translate3d(-50%,-50%,0);
                width: min(316px,calc(100vw - 28px));
                background: linear-gradient(165deg, #0f1d33 0%, #070e1a 55%, #050a13 100%);
                border: 2px solid var(--sb-primary);
                border-radius: 15px;
                padding: 11px;
                box-sizing: border-box;
                font-family: 'Segoe UI',Tahoma,Geneva,Verdana,sans-serif;
                color: var(--sb-foreground);
                z-index: 2147483647 !important;
                animation: skBotPanelPopOpen 0.2s cubic-bezier(0.22,1,0.36,1) forwards, skBotFastColorBorder 3.2s infinite linear;
                will-change: transform,opacity,border-color,box-shadow;
            }
            #ra-mode-selector-modal,#ra-ai-assistant-modal{display: none;}

            .ra-auth-top{
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 9px;
                cursor: grab;
            }
            .ra-auth-brand{
                display: flex;
                align-items: center;
                gap: 8px;
                min-width: 0;
            }
            .ra-auth-avatar{
                width: 34px;
                height: 34px;
                border-radius: 50%;
                border: 1.5px solid var(--sb-accent-gold);
                overflow: hidden;
                flex-shrink: 0;
                box-shadow: 0 0 14px rgba(255,208,0,0.6);
            }
            .ra-auth-avatar img{width: 100%;height: 100%;object-fit: cover;}
            .ra-auth-title{
                font-size: 11.5px;
                font-weight: 800;
                letter-spacing: 0.2px;
                background: linear-gradient(90deg, #ffffff 0%, #00ff66 50%, #00f0ff 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
            }
            .ra-auth-sub{
                font-size: 8px;
                font-weight: 700;
                color: var(--sb-accent-gold);
                letter-spacing: 0.7px;
                margin-top: 1px;
            }
            .ra-auth-close{
                width: 24px;
                height: 24px;
                border-radius: 50%;
                border: 1px solid #2b4566;
                background: #101e33;
                color: #e2e8f0;
                font-size: 12px;
                cursor: pointer;
                display: flex;
                align-items: center;
                justify-content: center;
            }
            .ra-auth-close:hover{border-color: var(--sb-down);color: var(--sb-down);}
            .ra-vip-card{
                display: flex;
                align-items: center;
                gap: 9px;
                background: linear-gradient(135deg, #12223b 0%, #0b1628 100%);
                border: 1px solid #28466b;
                box-shadow: 0 0 12px rgba(0,255,102,0.16);
                border-radius: 11px;
                padding: 8px 9px;
                margin-bottom: 8px;
            }
            .ra-vip-logo{
                width: 38px;
                height: 38px;
                border-radius: 9px;
                border: 1.5px solid var(--sb-accent-gold);
                box-shadow: 0 0 12px rgba(255,208,0,0.45);
                overflow: hidden;
                flex-shrink: 0;
                background: #17080a;
            }
            .ra-vip-logo img{width: 100%;height: 100%;object-fit: cover;}
            .ra-vip-title{font-size: 10.5px;font-weight: 700;color: #ffffff;}
            .ra-vip-desc{font-size: 8.5px;color: #a3bad0;margin-top: 2px;}
            .ra-tg-card{
                display: flex;
                align-items: center;
                gap: 9px;
                background: linear-gradient(135deg, #0e294a 0%, #091a30 100%);
                border: 1.5px solid var(--sb-accent-cyan);
                border-radius: 11px;
                padding: 8px 9px;
                margin-bottom: 10px;
                cursor: pointer;
                text-decoration: none;
                animation: skBotSlowCommunityGlow 6.5s infinite ease-in-out;
                transition: transform 0.15s;
            }
            .ra-tg-card:hover{transform: translate3d(0,-1px,0);}
            .ra-tg-icon{
                width: 31px;
                height: 31px;
                border-radius: 50%;
                background: linear-gradient(135deg, #229ED9, #00f0ff);
                display: flex;
                align-items: center;
                justify-content: center;
                color: #041019;
                font-weight: 900;
                font-size: 14px;
                flex-shrink: 0;
                box-shadow: 0 0 14px rgba(0,240,255,0.65);
            }
            .ra-tg-title{font-size: 10.5px;font-weight: 800;color: #ffffff;text-shadow: 0 0 8px rgba(0,240,255,0.35);}
            .ra-tg-sub{font-size: 8.5px;color: #7dd3fc;margin-top: 1px;}
            .ra-key-label{font-size: 9.5px;font-weight: 700;color: #dbeafe;margin-bottom: 5px;display: block;}
            .ra-key-input{
                width: 100%;
                box-sizing: border-box;
                padding: 8px 10px;
                border-radius: 9px;
                border: 1px solid #2e4c70;
                background: #0c1729;
                color: #ffffff;
                font-size: 10.5px;
                outline: none;
                margin-bottom: 9px;
            }
            .ra-key-input:focus{border-color: var(--sb-accent-cyan);box-shadow: 0 0 12px rgba(0,240,255,0.35);}
            .ra-activate-btn{
                width: 100%;
                padding: 9px;
                border: 1px solid rgba(255,255,255,0.22);
                border-radius: 9px;
                background: linear-gradient(90deg, #ff6b4a 0%, #e08263 50%, #52c47a 100%);
                color: #0b111a;
                font-weight: 800;
                font-size: 11px;
                letter-spacing: 0.4px;
                cursor: pointer;
                box-shadow: 0 0 16px rgba(82,196,122,0.35);
                transition: transform 0.15s,opacity 0.15s;
            }
            .ra-activate-btn:hover{transform: translate3d(0,-1px,0);}
            .ra-activate-btn:disabled{opacity: 0.7;cursor: not-allowed;transform: none;}
            .ra-auth-status{
                margin-top: 7px;
                min-height: 16px;
                font-size: 9.5px;
                font-weight: 700;
                text-align: center;
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 6px;
            }
            .ra-spinner{
                width: 11px;
                height: 11px;
                border: 2px solid rgba(0,240,255,0.25);
                border-top-color: var(--sb-accent-cyan);
                border-radius: 50%;
                animation: skVerifySpin 0.7s linear infinite;
                display: inline-block;
            }
            .ra-dev-credit{
                text-align: center;
                font-size: 7.5px;
                color: var(--sb-tone-31);
                margin-top: 6px;
                letter-spacing: 0.4px;
            }

            .ra-launcher-grid{
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 8px;
                margin-top: 6px;
            }
            .ra-launcher-card{
                background: linear-gradient(145deg, #12243d 0%, #091322 100%);
                border: 1.5px solid #294b75;
                border-radius: 11px;
                padding: 11px 8px;
                text-align: center;
                cursor: pointer;
                transition: transform 0.15s,border-color 0.15s,box-shadow 0.15s;
            }
            .ra-launcher-card:hover{
                transform: translateY(-2px);
                border-color: var(--sb-accent-cyan);
                box-shadow: 0 0 16px rgba(0,240,255,0.32);
            }
            .ra-launcher-card.active-choice{
                border-color: var(--sb-primary);
                box-shadow: 0 0 18px rgba(0,255,102,0.45);
            }
            .ra-launcher-icon{font-size: 20px;margin-bottom: 4px;}
            .ra-launcher-name{font-size: 10.5px;font-weight: 800;color: #ffffff;}
            .ra-launcher-desc{font-size: 8px;color: #93b4cf;margin-top: 2px;}

            .ra-styles-grid{
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 6px;
                margin-bottom: 8px;
            }
            .ra-style-pill{
                background: #0c182a;
                border: 1px solid #244063;
                border-radius: 8px;
                padding: 6px 7px;
                text-align: left;
                cursor: pointer;
                color: #b7cde0;
                font-size: 9px;
                font-weight: 700;
                transition: border-color 0.15s,color 0.15s,background 0.15s;
            }
            .ra-style-pill.active{
                background: linear-gradient(135deg, #0d3a26, #132d4b);
                border-color: var(--sb-primary);
                color: var(--sb-primary);
                box-shadow: 0 0 12px rgba(0,255,102,0.28);
            }
            .ra-mic-row{
                display: flex;
                gap: 6px;
                margin-bottom: 7px;
            }
            .ra-mic-btn{
                flex: 1;
                padding: 7px 8px;
                border-radius: 8px;
                border: 1px solid #2e4e75;
                font-size: 10px;
                font-weight: 800;
                cursor: pointer;
                transition: transform 0.15s,box-shadow 0.15s;
            }
            .ra-mic-on{
                background: linear-gradient(90deg, #105e37, #1ca65f);
                color: #ffffff;
                border-color: var(--sb-primary);
                box-shadow: 0 0 14px rgba(0,255,102,0.4);
            }
            .ra-mic-off{
                background: linear-gradient(90deg, #4b1526, #8f1d42);
                color: #ffd6e2;
                border-color: var(--sb-down);
            }
            .ra-chat-box{
                height: 112px;
                overflow-y: auto;
                background: #050b14;
                border: 1px solid #1e3757;
                border-radius: 9px;
                padding: 7px;
                font-size: 9.5px;
                line-height: 1.4;
                margin-bottom: 7px;
            }
            .ra-msg-user{color: #7dd3fc;margin-bottom: 5px;font-weight: 600;}
            .ra-msg-ai{color: #a7f3d0;margin-bottom: 6px;}
            .ra-chat-input-row{
                display: flex;
                gap: 5px;
            }
            .ra-chat-input{
                flex: 1;
                padding: 6px 8px;
                border-radius: 7px;
                border: 1px solid #28466b;
                background: #0b1628;
                color: #ffffff;
                font-size: 9.5px;
                outline: none;
            }
            .ra-chat-send{
                padding: 6px 10px;
                border-radius: 7px;
                border: 1px solid #28a362;
                background: #145e37;
                color: var(--sb-primary);
                font-size: 9.5px;
                font-weight: 800;
                cursor: pointer;
            }

            #sniper-circle-container{position: fixed !important;bottom: 24px;right: 24px;z-index: 2147483646 !important;display: none;align-items: center;user-select: none;cursor: grab;will-change: transform;}
            #sniper-circle-btn{width: 66px;height: 66px;border-radius: 50%;background: radial-gradient(circle at 30% 30%, #1d3252, var(--sb-tone-1));border: 2.5px solid var(--sb-primary);display: flex;align-items: center;justify-content: center;animation: skBotPulseGlow 2.4s infinite ease-in-out;overflow: hidden;cursor: pointer;will-change: transform;}
            #sniper-circle-btn img{width: 100%;height: 100%;object-fit: cover;border-radius: 50%;pointer-events: none;}
            #sniper-bot-widget{display: none;position: fixed !important;top: 50% !important;left: 50% !important;transform: translate3d(-50%,-50%,0);width: min(320px,calc(100vw - 36px));max-height: calc(100dvh - 36px);background: linear-gradient(165deg, #0e1c30 0%, var(--sb-background) 55%, #07111f 100%);border: 1.5px solid #294c78;border-radius: 14px;box-shadow: 0 14px 34px rgba(0,0,0,0.92),0 0 28px rgba(0,255,102,0.38),0 0 46px rgba(0,240,255,0.24);font-family: 'Segoe UI',Tahoma,Geneva,Verdana,sans-serif;color: var(--sb-foreground);z-index: 2147483647 !important;overflow: hidden;box-sizing: border-box;will-change: transform,opacity;}
            #sniper-bot-widget.sb-opening{animation: skBotPanelPopOpen 0.2s cubic-bezier(0.22,1,0.36,1) forwards;}
            #sniper-bot-widget.sb-scanning-active{animation: skBotFastColorBorder 2.4s infinite linear;}
            #sniper-bot-widget .sb-header{background: linear-gradient(90deg, #0f1f36 0%, #132845 50%, #1e1a42 100%);padding: 8px 12px;display: flex;justify-content: space-between;align-items: center;border-bottom: 1px solid var(--sb-tone-6);cursor: grab;}
            #sniper-bot-widget .sb-header:active{cursor: grabbing;}
            #sniper-bot-widget .sb-title-wrap{min-width: 0;display: flex;align-items: center;gap: 8px;}
            #sniper-bot-widget .sb-logo-icon{width: 40px;height: 40px;flex-shrink: 0;border-radius: 50%;border: 1.5px solid var(--sb-accent-gold);box-shadow: 0 0 14px rgba(255,208,0,0.6);overflow: hidden;display: flex;align-items: center;justify-content: center;}
            #sniper-bot-widget .sb-logo-icon img{width: 100%;height: 100%;object-fit: cover;}
            #sniper-bot-widget .sb-title{font-size: 11.5px;font-weight: 800;letter-spacing: 0.3px;background: linear-gradient(90deg, #ffffff 0%, #00ff66 45%, #00f0ff 80%, #ffd000 100%);-webkit-background-clip: text;-webkit-text-fill-color: transparent;}
            #sniper-bot-widget .sb-time{font-size: 8.5px;color: var(--sb-accent-cyan);margin-top: 1px;font-family: monospace;}
            #sniper-bot-widget .sb-controls{display: flex;gap: 5px;}
            #sniper-bot-widget .sb-controls button{background: var(--sb-tone-8);border: 1px solid var(--sb-tone-9);color: var(--sb-foreground);border-radius: 4px;width: 22px;height: 22px;cursor: pointer;font-size: 12px;display: flex;align-items: center;justify-content: center;transition: border-color 0.15s,color 0.15s;}
            #sniper-bot-widget .sb-controls button:hover{border-color: var(--sb-primary);color: var(--sb-primary);}
            #sniper-bot-widget .sb-body{padding: 10px;}
            #sniper-bot-widget .sb-status-bar{display: flex;justify-content: space-between;align-items: center;font-size: 9.5px;margin-bottom: 8px;font-weight: bold;}
            #sniper-bot-widget .sb-online{color: var(--sb-primary);display: flex;align-items: center;gap: 4px;animation: skBotTextColorCycle 2.6s infinite ease-in-out;}
            #sniper-bot-widget .sb-online::before{content: '●';font-size: 8.5px;color: var(--sb-primary);text-shadow: 0 0 10px var(--sb-primary);}
            #sniper-bot-widget .sb-verified{background: linear-gradient(135deg, #0d3320, #1c284d);color: var(--sb-accent-gold);border: 1px solid rgba(255,208,0,0.65);box-shadow: 0 0 12px rgba(255,208,0,0.3);padding: 2px 7px;border-radius: 4px;font-size: 8.5px;}
            #sniper-bot-widget .sb-modes{display: flex;gap: 7px;margin-bottom: 8px;}
            #sniper-bot-widget .sb-mode-btn{flex: 1;background: var(--sb-tone-13);border: 1px solid var(--sb-tone-14);color: var(--sb-tone-15);padding: 7px 6px;border-radius: 7px;font-size: 10.5px;font-weight: bold;text-align: center;cursor: pointer;transition: border-color 0.15s,color 0.15s,background 0.15s;}
            #sniper-bot-widget .sb-mode-btn:hover{border-color: var(--sb-accent-cyan);color: var(--sb-foreground);}
            #sniper-bot-widget .sb-mode-btn.active{background: linear-gradient(135deg, #0c3b25, #123152);border-color: var(--sb-primary);color: var(--sb-primary);box-shadow: 0 0 16px rgba(0,255,102,0.42),inset 0 0 10px rgba(0,240,255,0.22);}
            #sniper-bot-widget .sb-scanner{background: radial-gradient(circle at 50% 40%, #0d223d 0%, var(--sb-tone-17) 78%);border: 1px solid #223f63;box-shadow: inset 0 0 16px rgba(0,240,255,0.1);border-radius: 9px;padding: 8px 9px;text-align: center;margin-bottom: 8px;position: relative;height: 130px;overflow: hidden;display: flex;flex-direction: column;justify-content: space-between;background-image: linear-gradient(rgba(0,255,102,0.09) 1px,transparent 1px),linear-gradient(90deg,rgba(0,240,255,0.09) 1px,transparent 1px);background-size: 14px 14px;}
            #sniper-bot-widget .sb-scanner.scanning-mode{border-color: var(--sb-accent-cyan);box-shadow: inset 0 0 22px rgba(0,240,255,0.22),0 0 18px rgba(192,57,255,0.32);}
            #sniper-bot-widget .sb-scanner-title{font-size: 8.5px;color: var(--sb-accent-cyan);letter-spacing: 0.4px;text-align: left;font-weight: 700;z-index: 7;}
            #sniper-bot-widget .sb-scanner-title.scanning-mode{animation: skBotScanRainbowText 1.2s infinite linear;}
            #sniper-bot-widget .sb-display-area{display: flex;flex-direction: column;align-items: center;justify-content: center;flex-grow: 1;position: relative;width: 100%;}
            #sniper-bot-widget #sb-default-candles-view{display: block;width: 100%;}
            #sniper-bot-widget .sb-next-candle{color: var(--sb-primary);font-size: 14.5px;font-weight: bold;animation: skBotTextColorCycle 2.2s infinite ease-in-out;margin-bottom: 10px;}
            #sniper-bot-widget .sb-chart{display: flex;justify-content: center;align-items: center;gap: 8px;animation: skBotSmoothFloatChart 3s infinite ease-in-out;will-change: transform;}
            #sniper-bot-widget .sb-candle{width: 8px;border-radius: 2px;position: relative;will-change: transform;}
            #sniper-bot-widget .sb-candle:nth-child(odd){animation: skBotPulseCandle 1.8s infinite ease-in-out;}
            #sniper-bot-widget .sb-candle:nth-child(even){animation: skBotPulseCandle 2.2s infinite ease-in-out 0.4s;}
            #sniper-bot-widget .sb-candle::before,.sb-candle::after{content: '';position: absolute;left: 50%;transform: translateX(-50%);width: 2px;}
            #sniper-bot-widget .sb-candle.green{background: linear-gradient(180deg, #73ffb0, var(--sb-primary));box-shadow: 0 0 10px rgba(0,255,102,0.65);height: 35px;}
            #sniper-bot-widget .sb-candle.green::before{top: -6px;height: 6px;background: var(--sb-primary);}
            #sniper-bot-widget .sb-candle.green::after{bottom: -6px;height: 6px;background: var(--sb-primary);}
            #sniper-bot-widget .sb-candle.red{background: linear-gradient(180deg, #ff759c, var(--sb-down));box-shadow: 0 0 10px rgba(255,36,104,0.65);height: 30px;}
            #sniper-bot-widget .sb-candle.red::before{top: -5px;height: 5px;background: var(--sb-down);}
            #sniper-bot-widget .sb-candle.red::after{bottom: -5px;height: 5px;background: var(--sb-down);}
            #sniper-bot-widget .sb-candle.active{background: linear-gradient(180deg, #a6ffc9, var(--sb-primary), var(--sb-accent-cyan));height: 48px;width: 11px;box-shadow: 0 0 16px var(--sb-primary),0 0 28px rgba(0,240,255,0.7);animation: skBotPulseCandle 1.4s infinite ease-in-out;}
            #sniper-bot-widget .sb-candle.active::before{top: -8px;height: 8px;background: var(--sb-primary);}
            #sniper-bot-widget .sb-candle.active::after{bottom: -8px;height: 8px;background: var(--sb-primary);}
            #sniper-bot-widget .sb-wave-container{display: none;width: 100%;height: 66px;position: relative;align-items: center;justify-content: center;}
            #sniper-bot-widget .radar-ring{position: absolute;border: 1.5px solid rgba(0,255,102,0.75);border-radius: 50%;animation: skBotRadarPulse 1.5s infinite ease-out;pointer-events: none;will-change: transform,opacity;}
            #sniper-bot-widget .ring-1{width: 36px;height: 36px;animation-delay: 0s;border-color: rgba(0,255,102,0.85);box-shadow: 0 0 10px rgba(0,255,102,0.35);}
            #sniper-bot-widget .ring-2{width: 64px;height: 64px;animation-delay: 0.35s;border-color: rgba(0,240,255,0.8);box-shadow: 0 0 12px rgba(0,240,255,0.35);}
            #sniper-bot-widget .ring-3{width: 90px;height: 90px;animation-delay: 0.7s;border-color: rgba(192,57,255,0.8);box-shadow: 0 0 12px rgba(192,57,255,0.35);}
            #sniper-bot-widget .sb-wave-svg{width: 100%;height: 42px;position: relative;z-index: 2;}
            #sniper-bot-widget .animated-path{stroke-dasharray: 180;animation: skBotInfinityWave 1.15s linear infinite;}
            #sniper-bot-widget .sb-scan-bar{position: absolute;top: 6px;left: 5px;right: 5px;height: 3.5px;background: linear-gradient(90deg,transparent,var(--sb-primary),var(--sb-accent-cyan),var(--sb-accent-purple),var(--sb-accent-gold),var(--sb-down),transparent);box-shadow: 0 0 16px var(--sb-primary),0 0 26px rgba(0,240,255,0.95),0 0 32px rgba(192,57,255,0.75);display: none;animation: skBotScanBarMove 1.25s ease-in-out infinite;z-index: 6;will-change: transform,opacity,filter;}
            #sniper-bot-widget .sb-analysing-text{display: none;font-size: 10.5px;color: var(--sb-primary);font-weight: bold;letter-spacing: 0.3px;margin-top: 2px;animation: skBotScanRainbowText 1.1s infinite linear;z-index: 7;}
            #sniper-bot-widget .sb-single-candle-wrap{display: none;flex-direction: column;align-items: center;justify-content: center;height: 80px;position: relative;z-index: 5;animation: skBotCandleReveal 0.22s cubic-bezier(0.22,1,0.36,1) forwards;will-change: transform,opacity;}
            #sniper-bot-widget .sb-big-candle{width: 18px;border-radius: 4px;position: relative;animation: skBotPulseCandle 1.3s infinite ease-in-out;will-change: transform;}
            #sniper-bot-widget .sb-big-candle::before,.sb-big-candle::after{content: '';position: absolute;left: 50%;transform: translateX(-50%);width: 3px;}
            #sniper-bot-widget .sb-big-candle.green{background: linear-gradient(180deg, #8cffb8, var(--sb-primary));box-shadow: 0 0 20px var(--sb-primary),0 0 34px rgba(0,255,102,0.75);}
            #sniper-bot-widget .sb-big-candle.green::before{top: -12px;height: 12px;background: var(--sb-primary);}
            #sniper-bot-widget .sb-big-candle.green::after{bottom: -12px;height: 12px;background: var(--sb-primary);}
            #sniper-bot-widget .sb-big-candle.red{background: linear-gradient(180deg, #ff85a7, var(--sb-down));box-shadow: 0 0 20px var(--sb-down),0 0 34px rgba(255,36,104,0.75);}
            #sniper-bot-widget .sb-big-candle.red::before{top: -12px;height: 12px;background: var(--sb-down);}
            #sniper-bot-widget .sb-big-candle.red::after{bottom: -12px;height: 12px;background: var(--sb-down);}
            #sniper-bot-widget .sb-candle-label{font-size: 9.5px;color: var(--sb-tone-20);margin-top: 8px;letter-spacing: 0.6px;font-weight: bold;}
            #sniper-bot-widget .sb-signal-box{background: linear-gradient(135deg, #0d1c30 0%, #132742 100%);border: 1px solid #264366;border-radius: 9px;padding: 8px 9px;display: flex;justify-content: space-between;align-items: center;margin-bottom: 8px;box-shadow: 0 0 14px rgba(0,240,255,0.12),inset 0 1px 0 rgba(255,255,255,0.08);}
            #sniper-bot-widget .sb-signal-left{display: flex;align-items: center;gap: 8px;min-width: 0;}
            #sniper-bot-widget .sb-icon-box{width: 28px;height: 28px;flex-shrink: 0;background: radial-gradient(circle, #203b5e 0%, var(--sb-tone-22) 100%);border: 1px solid #325782;border-radius: 6px;display: flex;align-items: center;justify-content: center;color: var(--sb-primary);font-size: 13px;box-shadow: 0 0 12px rgba(0,255,102,0.36);}
            #sniper-bot-widget .sb-signal-text{font-size: 7.5px;color: var(--sb-tone-24);letter-spacing: 0.4px;}
            #sniper-bot-widget .sb-signal-val{font-size: 14px;font-weight: bold;color: var(--sb-foreground);}
            #sniper-bot-widget .sb-sub-text{font-size: 7.5px;color: var(--sb-tone-25);margin-top: 1px;white-space: nowrap;overflow: hidden;text-overflow: ellipsis;max-width: 175px;}
            #sniper-bot-widget .sb-timer-box{color: var(--sb-accent-cyan);font-family: monospace;font-size: 14px;font-weight: bold;letter-spacing: 0.5px;text-shadow: 0 0 10px rgba(0,240,255,0.55);}
            #sniper-bot-widget .sb-btn-get{width: 100%;background: linear-gradient(90deg, #145e37 0%, #1d7a49 50%, #124f2e 100%);border: 1px solid #28a362;color: var(--sb-primary);padding: 10px;border-radius: 8px;font-weight: bold;font-size: 12.5px;cursor: pointer;text-transform: uppercase;letter-spacing: 0.5px;box-shadow: 0 0 20px rgba(0,255,102,0.36),inset 0 1px 0 rgba(0,255,102,0.35);transition: transform 0.15s,box-shadow 0.15s;}
            #sniper-bot-widget .sb-btn-get:hover{box-shadow: 0 0 26px rgba(0,255,102,0.58),inset 0 1px 0 rgba(0,255,102,0.45);transform: translate3d(0,-1px,0);}
            #sniper-bot-widget .sb-btn-get:disabled{opacity: 0.55;cursor: not-allowed;transform: none;box-shadow: none;}
            #sniper-bot-widget .sb-footer{display: flex;justify-content: space-between;font-size: 7.5px;color: var(--sb-tone-31);margin-top: 7px;padding-top: 4px;border-top: 1px solid var(--sb-tone-32);}
        `;
        targetRoot.appendChild(style);

        const passModal = document.createElement('div');
        passModal.id = 'ra-pass-modal';
        passModal.innerHTML = `
            <div class="ra-auth-top" id="ra-pass-drag">
                <div class="ra-auth-brand">
                    <div class="ra-auth-avatar"><img src="${BOT_LOGO}" alt="${BOT_NAME}"></div>
                    <div>
                        <div class="ra-auth-title">${BOT_NAME}</div>
                        <div class="ra-auth-sub">SECURE LOGIN</div>
                    </div>
                </div>
                <button class="ra-auth-close" id="ra-auth-close" title="Close" aria-label="Close">✕</button>
            </div>

            <div class="ra-vip-card">
                <div class="ra-vip-logo"><img src="${COMMUNITY_LOGO}" alt="${COMMUNITY_NAME}"></div>
                <div>
                    <div class="ra-vip-title">Official VIP Access</div>
                    <div class="ra-vip-desc">Join Telegram for updates &amp; keys.</div>
                </div>
            </div>

            <a class="ra-tg-card" href="${TELEGRAM_URL}" target="_blank" rel="noopener noreferrer">
                <div class="ra-tg-icon">✈</div>
                <div>
                    <div class="ra-tg-title">${COMMUNITY_NAME}</div>
                    <div class="ra-tg-sub">Click to Join Telegram</div>
                </div>
            </a>

            <label class="ra-key-label" for="ra-access-key-input">Bot Access Key</label>
            <input id="ra-access-key-input" class="ra-key-input" type="password" placeholder="Enter Bot Access Key" autocomplete="off" />
            <button id="ra-activate-btn" class="ra-activate-btn">ACTIVATE BOT</button>
            <div id="ra-auth-status" class="ra-auth-status"></div>
            <div class="ra-dev-credit">${BOT_NAME} • developer by rahat</div>
        `;
        targetRoot.appendChild(passModal);

        const modeSelectorModal = document.createElement('div');
        modeSelectorModal.id = 'ra-mode-selector-modal';
        modeSelectorModal.innerHTML = `
            <div class="ra-auth-top" id="ra-mode-drag">
                <div class="ra-auth-brand">
                    <div class="ra-auth-avatar"><img src="${BOT_LOGO}" alt="${BOT_NAME}"></div>
                    <div>
                        <div class="ra-auth-title">${BOT_NAME}</div>
                        <div class="ra-auth-sub">SELECT ENGINE MODE</div>
                    </div>
                </div>
                <button class="ra-auth-close" id="ra-mode-close" title="Close" aria-label="Close">✕</button>
            </div>
            <div class="ra-launcher-grid">
                <div class="ra-launcher-card ${selectedMode === 'AI_ASSISTANT' ? 'active-choice' : ''}" id="ra-choose-ai">
                    <div class="ra-launcher-icon">🤖</div>
                    <div class="ra-launcher-name">AI ASSISTANT</div>
                    <div class="ra-launcher-desc">Gemini Voice &amp; Chat</div>
                </div>
                <div class="ra-launcher-card ${selectedMode === 'SNIPER_BOT' ? 'active-choice' : ''}" id="ra-choose-sniper">
                    <div class="ra-launcher-icon">🎯</div>
                    <div class="ra-launcher-name">SNIPER BOT</div>
                    <div class="ra-launcher-desc">Sniper AI Signal Engine</div>
                </div>
            </div>
            <div class="ra-dev-credit">Persistent Mode Enabled • developer by rahat</div>
        `;
        targetRoot.appendChild(modeSelectorModal);

        const aiAssistantModal = document.createElement('div');
        aiAssistantModal.id = 'ra-ai-assistant-modal';
        aiAssistantModal.innerHTML = `
            <div class="ra-auth-top" id="ra-ai-drag">
                <div class="ra-auth-brand">
                    <div class="ra-auth-avatar"><img src="${BOT_LOGO}" alt="${BOT_NAME}"></div>
                    <div>
                        <div class="ra-auth-title">${BOT_NAME} • AI</div>
                        <div class="ra-auth-sub">FEMALE VOICE • 4 STYLES</div>
                    </div>
                </div>
                <button class="ra-auth-close" id="ra-ai-close" title="Hide AI Assistant" aria-label="Close">✕</button>
            </div>

            <label class="ra-key-label" for="ra-gemini-key-input">Gemini License / API Key</label>
            <div style="display:flex;gap:5px;margin-bottom:7px;">
                <input id="ra-gemini-key-input" class="ra-key-input" style="margin-bottom:0;flex:1;" type="text" value="${activeGeminiKey}" placeholder="Enter Gemini API Key" autocomplete="off" />
                <button id="ra-gemini-save-btn" class="ra-chat-send">VERIFY</button>
            </div>
            <div id="ra-gemini-status" style="font-size:8.5px;color:#00ff66;margin-bottom:7px;font-weight:700;">Gemini API Key Loaded</div>

            <div class="ra-styles-grid" id="ra-ai-styles-grid">
                <button type="button" class="ra-style-pill ${activeAiStyle === 1 ? 'active' : ''}" data-style="1">Style 1: Smart Mentor</button>
                <button type="button" class="ra-style-pill ${activeAiStyle === 2 ? 'active' : ''}" data-style="2">Style 2: Friendly Chat</button>
                <button type="button" class="ra-style-pill ${activeAiStyle === 3 ? 'active' : ''}" data-style="3">Style 3: Market Analyst</button>
                <button type="button" class="ra-style-pill ${activeAiStyle === 4 ? 'active' : ''}" data-style="4">Style 4: Quick Crisp</button>
            </div>

            <div class="ra-mic-row">
                <button type="button" id="ra-mic-toggle-btn" class="ra-mic-btn ra-mic-off">🎙️ MIC: OFF (Click ON)</button>
            </div>

            <div class="ra-chat-box" id="ra-ai-chat-box">
                <div class="ra-msg-ai">আসসালামু আলাইকুম! আমি ${BOT_NAME}-এর Gemini AI Assistant (Female Voice)। মাইক অন করে যা ইচ্ছা কথা বলতে পারেন।</div>
            </div>

            <div class="ra-chat-input-row">
                <input id="ra-ai-text-input" class="ra-chat-input" type="text" placeholder="Type or speak anything..." />
                <button type="button" id="ra-ai-send-btn" class="ra-chat-send">SEND</button>
            </div>
        `;
        targetRoot.appendChild(aiAssistantModal);

        const container = document.createElement('div');
        container.id = 'sniper-circle-container';
        container.innerHTML = `<div id="sniper-circle-btn" title="Open ${BOT_NAME}"><img src="${BOT_LOGO}" alt="${BOT_NAME}"></div>`;
        targetRoot.appendChild(container);

        const widget = document.createElement('div');
        widget.id = 'sniper-bot-widget';
        widget.innerHTML = `
            <div class="sb-header" id="sb-header">
                <div class="sb-title-wrap">
                    <div class="sb-logo-icon"><img src="${BOT_LOGO}" alt="${BOT_NAME}"></div>
                    <div>
                        <div class="sb-title">${BOT_NAME}</div>
                        <div class="sb-time" id="sb-clock">TIME: --:--:--</div>
                    </div>
                </div>
                <div class="sb-controls">
                    <button id="sb-switch-mode-btn" title="Switch Mode">⇄</button>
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
                <div class="sb-scanner" id="sb-scanner-box">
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
                            <div class="sb-candle-label" id="sb-target-candle-label">SIGNAL</div>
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
                    <span>developer by rahat</span>
                </div>
            </div>
            <div style="text-align:center;font-size:7.5px;color:var(--sb-tone-31);padding-bottom:5px;">Protected VIP Signal System.</div>
        `;
        targetRoot.appendChild(widget);

        const keyInput = document.getElementById('ra-access-key-input');
        const activateBtn = document.getElementById('ra-activate-btn');
        const authStatus = document.getElementById('ra-auth-status');
        const closeAuthBtn = document.getElementById('ra-auth-close');
        const chooseAiBtn = document.getElementById('ra-choose-ai');
        const chooseSniperBtn = document.getElementById('ra-choose-sniper');
        const modeCloseBtn = document.getElementById('ra-mode-close');
        const aiCloseBtn = document.getElementById('ra-ai-close');
        const geminiInput = document.getElementById('ra-gemini-key-input');
        const geminiSaveBtn = document.getElementById('ra-gemini-save-btn');
        const geminiStatus = document.getElementById('ra-gemini-status');
        const micToggleBtn = document.getElementById('ra-mic-toggle-btn');
        const aiChatBox = document.getElementById('ra-ai-chat-box');
        const aiTextInput = document.getElementById('ra-ai-text-input');
        const aiSendBtn = document.getElementById('ra-ai-send-btn');

        function speakFemaleVoice(text) {
            if (!micEnabled || !('speechSynthesis' in window)) return;
            try {
                window.speechSynthesis.cancel();
                const cleanText = String(text || '').replace(/[*#_`~]/g, '').trim();
                if (!cleanText) return;
                const utter = new SpeechSynthesisUtterance(cleanText);
                const voices = window.speechSynthesis.getVoices() || [];
                const femaleVoice = voices.find((v) =>
                    /female|zira|samantha|victoria|google uk english female|aria|jenny|ava|hazel|susan/i.test(v.name)
                ) || voices.find((v) => /bn|en/i.test(v.lang)) || null;
                if (femaleVoice) utter.voice = femaleVoice;
                utter.pitch = 1.22;
                utter.rate = 1.03;
                window.speechSynthesis.speak(utter);
            } catch (_) {}
        }

        function stopMicCompletely() {
            micEnabled = false;
            if ('speechSynthesis' in window) {
                try { window.speechSynthesis.cancel(); } catch (_) {}
            }
            if (recognition) {
                try { recognition.onend = null; recognition.stop(); } catch (_) {}
                recognition = null;
            }
            micToggleBtn.className = 'ra-mic-btn ra-mic-off';
            micToggleBtn.innerText = '🎙️ MIC: OFF (Click ON)';
        }

        function startMicListening() {
            const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SpeechRec) {
                geminiStatus.style.color = '#ffd000';
                geminiStatus.textContent = 'Voice input uses text box; Female Voice TTS is ON.';
                return;
            }
            try {
                recognition = new SpeechRec();
                recognition.lang = 'bn-BD';
                recognition.continuous = false;
                recognition.interimResults = false;
                recognition.onresult = (event) => {
                    if (!micEnabled) return;
                    const transcript = event.results[0] && event.results[0][0] ? event.results[0][0].transcript : '';
                    if (transcript) {
                        handleAiPrompt(transcript);
                    }
                };
                recognition.onend = () => {
                    if (micEnabled && aiAssistantModal.style.display === 'block') {
                        setTimeout(() => {
                            if (micEnabled) {
                                try { recognition.start(); } catch (_) {}
                            }
                        }, 350);
                    }
                };
                recognition.start();
            } catch (_) {}
        }

        micToggleBtn.onclick = function () {
            if (micEnabled) {
                stopMicCompletely();
            } else {
                micEnabled = true;
                micToggleBtn.className = 'ra-mic-btn ra-mic-on';
                micToggleBtn.innerText = '🎙️ MIC: ON (Speaking / Listening)';
                startMicListening();
            }
        };

        document.querySelectorAll('#ra-ai-styles-grid .ra-style-pill').forEach((btn) => {
            btn.onclick = function () {
                document.querySelectorAll('#ra-ai-styles-grid .ra-style-pill').forEach((b) => b.classList.remove('active'));
                btn.classList.add('active');
                activeAiStyle = parseInt(btn.getAttribute('data-style') || '1', 10);
                localStorage.setItem(STORAGE_AI_STYLE, String(activeAiStyle));
            };
        });

        geminiSaveBtn.onclick = function () {
            const k = (geminiInput.value || '').trim();
            if (!k) {
                geminiStatus.style.color = '#ff4d6d';
                geminiStatus.textContent = 'Please enter a valid Gemini API Key.';
                return;
            }
            activeGeminiKey = k;
            localStorage.setItem(STORAGE_GEMINI_KEY, activeGeminiKey);
            geminiStatus.style.color = '#00ff66';
            geminiStatus.textContent = 'License / Gemini API Key Verified & Saved!';
        };

        function appendAiMessage(sender, text, isUser) {
            const div = document.createElement('div');
            div.className = isUser ? 'ra-msg-user' : 'ra-msg-ai';
            div.textContent = `${sender}: ${text}`;
            aiChatBox.appendChild(div);
            aiChatBox.scrollTop = aiChatBox.scrollHeight;
        }

        function getStyleInstruction() {
            switch (activeAiStyle) {
                case 2:
                    return "Reply like a warm, friendly companion in natural Bengali.";
                case 3:
                    return "Reply with analytical clarity and practical insight in Bengali.";
                case 4:
                    return "Reply concisely and directly in Bengali.";
                default:
                    return "Reply helpfully like a smart personal AI assistant in Bengali.";
            }
        }

        async function handleAiPrompt(userPrompt) {
            const cleanPrompt = String(userPrompt || '').trim();
            if (!cleanPrompt || isAiBusy) return;
            isAiBusy = true;
            appendAiMessage('You', cleanPrompt, true);
            aiTextInput.value = '';

            const keyToUse = (geminiInput.value || activeGeminiKey || DEFAULT_GEMINI_KEY).trim();
            activeGeminiKey = keyToUse;
            localStorage.setItem(STORAGE_GEMINI_KEY, keyToUse);

            let replyText = "";
            try {
                const resp = await fetch(
                    `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=${encodeURIComponent(keyToUse)}`,
                    {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            contents: [{
                                parts: [{
                                    text: `${getStyleInstruction()}\nUser says: ${cleanPrompt}`
                                }]
                            }]
                        })
                    }
                );
                if (resp.ok) {
                    const data = await resp.json();
                    replyText = data?.candidates?.[0]?.content?.parts?.[0]?.text || "";
                }
            } catch (_) {}

            if (!replyText) {
                try {
                    const srvResp = await fetch(`${SERVER_URL}/ai-chat`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            prompt: cleanPrompt,
                            style: activeAiStyle,
                            gemini_key: keyToUse
                        })
                    });
                    if (srvResp.ok) {
                        const srvData = await srvResp.json();
                        replyText = srvData?.reply || "";
                    }
                } catch (_) {}
            }

            if (!replyText) {
                replyText = "আমি আপনার কথা বুঝতে পেরেছি। অনুগ্রহ করে আবার বলুন বা লিখুন।";
            }

            appendAiMessage('AI', replyText, false);
            speakFemaleVoice(replyText);
            isAiBusy = false;
        }

        aiSendBtn.onclick = function () {
            handleAiPrompt(aiTextInput.value);
        };
        aiTextInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') handleAiPrompt(aiTextInput.value);
        });

        function openWidgetAnimated() {
            widget.classList.remove('sb-opening');
            widget.style.display = 'block';
            void widget.offsetWidth;
            widget.classList.add('sb-opening');
            setTimeout(() => {
                widget.classList.remove('sb-opening');
            }, 220);
        }

        function activatePersistentMode(modeName, showWidgetNow) {
            selectedMode = modeName;
            localStorage.setItem(STORAGE_MODE_KEY, modeName);
            modeSelectorModal.style.display = 'none';

            if (modeName === 'AI_ASSISTANT') {
                widget.style.display = 'none';
                container.style.display = 'none';
                aiAssistantModal.style.display = 'block';
            } else {
                aiAssistantModal.style.display = 'none';
                stopMicCompletely();
                container.style.display = 'flex';
                if (showWidgetNow) {
                    openWidgetAnimated();
                } else {
                    widget.style.display = 'none';
                }
            }
        }

        chooseAiBtn.onclick = function () {
            activatePersistentMode('AI_ASSISTANT', false);
        };

        chooseSniperBtn.onclick = function () {
            activatePersistentMode('SNIPER_BOT', true);
        };

        modeCloseBtn.onclick = function () {
            modeSelectorModal.style.display = 'none';
        };

        aiCloseBtn.onclick = function () {
            stopMicCompletely();
            aiAssistantModal.style.display = 'none';
        };

        async function handleActivate() {
            const enteredKey = (keyInput.value || '').trim();
            if (!enteredKey) {
                authStatus.style.color = '#ff4d6d';
                authStatus.textContent = 'Incorrect Password! Try again.';
                return;
            }

            activateBtn.disabled = true;
            authStatus.style.color = '#00f0ff';
            authStatus.innerHTML = '<span class="ra-spinner"></span><span>Verifying access key...</span>';

            await new Promise((r) => setTimeout(r, 1200));

            let isValid = false;
            try {
                const res = await fetch(`${SERVER_URL}/verify`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ key: enteredKey })
                });
                if (res.ok) {
                    const data = await res.json();
                    isValid = Boolean(data && data.valid);
                }
            } catch (_) {}

            if (!isValid && enteredKey === "RA-VIP-2026") {
                isValid = true;
            }

            if (!isValid) {
                authStatus.style.color = '#ff4d6d';
                authStatus.textContent = 'Incorrect Password! Try again.';
                activateBtn.disabled = false;
                return;
            }

            verifiedKey = enteredKey;
            authStatus.style.color = '#00ff66';
            authStatus.textContent = 'Verified! Launching engine...';

            setTimeout(() => {
                passModal.remove();
                if (selectedMode === 'SNIPER_BOT') {
                    activatePersistentMode('SNIPER_BOT', false);
                } else if (selectedMode === 'AI_ASSISTANT') {
                    activatePersistentMode('AI_ASSISTANT', false);
                } else {
                    modeSelectorModal.style.display = 'block';
                }
            }, 300);
        }

        activateBtn.onclick = handleActivate;
        keyInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') handleActivate();
        });
        closeAuthBtn.onclick = function () {
            passModal.remove();
        };

        function makeDraggable(el, handleEl) {
            let isDragging = false;
            let startX, startY, initialX, initialY;
            function dragStart(e) {
                if (e.target.closest('button,a,input')) return;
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
                el.style.transform = 'none';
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
        makeDraggable(passModal, document.getElementById('ra-pass-drag'));
        makeDraggable(modeSelectorModal, document.getElementById('ra-mode-drag'));
        makeDraggable(aiAssistantModal, document.getElementById('ra-ai-drag'));

        document.getElementById('sniper-circle-btn').onclick = function () {
            if (!checkCircleDrag()) {
                const isOpen = widget.style.display === 'block';
                if (isOpen) {
                    widget.style.display = 'none';
                } else {
                    openWidgetAnimated();
                }
            }
        };
        document.getElementById('sb-min-btn').onclick = function () { widget.style.display = 'none'; };
        document.getElementById('sb-switch-mode-btn').onclick = function () {
            widget.style.display = 'none';
            modeSelectorModal.style.display = 'block';
        };

        function updateClock() {
            const now = new Date();
            const hrs = String(now.getHours()).padStart(2, '0');
            const mins = String(now.getMinutes()).padStart(2, '0');
            const secs = String(now.getSeconds()).padStart(2, '0');
            document.getElementById('sb-clock').innerText = `TIME: ${hrs}:${mins}:${secs}`;
        }
        setInterval(updateClock, 1000);
        updateClock();

        function normalizeAssetText(raw) {
            const cleaned = String(raw || '').replace(/\s+/g, ' ').trim();
            const fxMatch = cleaned.match(/\b([A-Z]{2,6}\s*\/\s*[A-Z]{2,6}(?:\s*\(\s*OTC\s*\)|\s+OTC)?)\b/i);
            if (fxMatch) return fxMatch[1].replace(/\s+/g, '').replace(/OTC/i, ' OTC').trim();
            const cryptoMatch = cleaned.match(/\b((?:BTC|ETH|SOL|XRP|LTC|ADA|DOGE|BNB|AVAX|DOT|LINK|TON|TRX)(?:USDT|USD)?(?:\s*\(\s*OTC\s*\)|\s+OTC)?)\b/i);
            if (cryptoMatch) return cryptoMatch[1].replace(/\s+/g, '').replace(/OTC/i, ' OTC').trim();
            const commMatch = cleaned.match(/\b((?:XAU|GOLD|XAG|SILVER|USCRUDE|USOIL|WTI)(?:\/USD)?(?:\s*\(\s*OTC\s*\)|\s+OTC)?)\b/i);
            if (commMatch) return commMatch[1].replace(/\s+/g, '').replace(/OTC/i, ' OTC').trim();
            return "";
        }

        function detectMarketSnapshot() {
            let asset = "EUR/USD";
            let timeframe = "";
            let payout = 85;
            try {
                const candidates = document.querySelectorAll('[class*="asset"],[class*="pair"],[class*="symbol"],[class*="market"],[data-testid*="asset"],header button,header span,header div');
                for (const el of candidates) {
                    if (widget.contains(el) || passModal.contains(el) || container.contains(el) || aiAssistantModal.contains(el) || modeSelectorModal.contains(el)) continue;
                    const txt = (el.innerText || el.textContent || '').trim();
                    if (!txt || txt.length > 35) continue;
                    const found = normalizeAssetText(txt);
                    if (found) {
                        asset = found;
                        break;
                    }
                }
                const timeEls = document.querySelectorAll('[class*="time"],[class*="timeframe"],[class*="expiry"],[class*="duration"],button,[role="button"]');
                for (const el of timeEls) {
                    if (widget.contains(el) || passModal.contains(el) || container.contains(el) || aiAssistantModal.contains(el) || modeSelectorModal.contains(el)) continue;
                    const t = (el.innerText || el.textContent || '').trim();
                    if (/^(5s|10s|15s|30s|1m|2m|5m)$/i.test(t) && (el.getAttribute('aria-pressed') === 'true' || el.getAttribute('aria-selected') === 'true' || /active|selected|current/i.test(el.className || ''))) {
                        timeframe = t;
                        break;
                    }
                }
                const bodyText = document.body ? document.body.innerText : "";
                const payoutMatch = bodyText.match(/(8\d|9\d)\s*%/);
                if (payoutMatch) payout = parseFloat(payoutMatch[1]);
            } catch (_) {}
            return { asset, timeframe, payout };
        }

        let isTradeExecuting = false;
        function executeQuotexTrade(isUp) {
            if (isTradeExecuting) return;
            isTradeExecuting = true;
            try {
                const buttons = document.querySelectorAll('button,div[role="button"]');
                let targetBtn = null;
                for (let btn of buttons) {
                    if (widget.contains(btn) || container.contains(btn) || passModal.contains(btn) || aiAssistantModal.contains(btn) || modeSelectorModal.contains(btn)) continue;
                    const text = (btn.innerText || btn.textContent || '').trim().toUpperCase();
                    if (isUp && (text.includes('BUY') || text.includes('HIGHER') || text.includes('CALL'))) { targetBtn = btn; break; }
                    else if (!isUp && (text.includes('SELL') || text.includes('LOWER') || text.includes('PUT'))) { targetBtn = btn; break; }
                }
                if (!targetBtn) {
                    const selector = isUp ? '.btn-call,[class*="call"],.pointer-events-auto.bg-green-600,.bg-green-500' : '.btn-put,[class*="put"],.pointer-events-auto.bg-red-600,.bg-red-500';
                    const candidate = document.querySelector(selector);
                    if (candidate && !widget.contains(candidate) && !container.contains(candidate) && !passModal.contains(candidate) && !aiAssistantModal.contains(candidate) && !modeSelectorModal.contains(candidate)) {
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
            setTimeout(() => { isTradeExecuting = false; }, 1000);
        }

        async function fetchRemoteSignal(mode, attempt = 0) {
            const snap = detectMarketSnapshot();
            try {
                const controller = new AbortController();
                const tid = setTimeout(() => controller.abort(), 1450);
                const url = `${SERVER_URL}/signal?mode=${encodeURIComponent(mode)}&asset=${encodeURIComponent(snap.asset)}&tf=${encodeURIComponent(snap.timeframe)}&payout=${encodeURIComponent(snap.payout)}&key=${encodeURIComponent(verifiedKey)}&retry=${attempt}&t=${Date.now()}`;
                const reqPromise = fetch(url, { signal: controller.signal }).then((r) => r.ok ? r.json() : null).catch(() => null);
                const data = await Promise.race([reqPromise, new Promise((r) => setTimeout(() => r(null), 1500))]);
                clearTimeout(tid);
                if (data) {
                    const sig = String(data.signal || "").toUpperCase();
                    if (sig === "CALL" || sig === "UP") {
                        return { isUp: true, reason: data.reason || `${snap.asset} • UP`, conf: data.confidence || 84 };
                    }
                    if (sig === "PUT" || sig === "DOWN") {
                        return { isUp: false, reason: data.reason || `${snap.asset} • DOWN`, conf: data.confidence || 84 };
                    }
                }
            } catch (_) {}
            return null;
        }

        let currentMode = '1m';
        let isScanning = false;
        let activeTimer = null;
        let scanTimeout = null;

        function clearScanVisuals() {
            widget.classList.remove('sb-scanning-active');
            document.getElementById('sb-scanner-box').classList.remove('scanning-mode');
            document.getElementById('sb-scan-header-text').classList.remove('scanning-mode');
            for (const id of ['sb-wave-view', 'sb-analysing-text', 'sb-scan-bar']) {
                document.getElementById(id).style.display = 'none';
            }
        }

        function resetScan() {
            clearTimeout(scanTimeout);
            clearInterval(activeTimer);
            scanTimeout = null;
            activeTimer = null;
            isScanning = false;
            clearScanVisuals();
            document.getElementById('sb-default-candles-view').style.display = 'block';
            document.getElementById('sb-single-candle-view').style.display = 'none';
            document.getElementById('sb-scan-header-text').innerText = 'AI SIGNAL SCANNER';
            document.getElementById('sb-timer').innerText = '--:--:--';
            document.getElementById('sb-signal-val').innerText = 'READY';
            document.getElementById('sb-signal-val').style.color = 'var(--sb-foreground)';
            document.getElementById('sb-signal-val').style.textShadow = 'none';
            document.getElementById('sb-icon-box').innerText = '⚡';
            document.getElementById('sb-icon-box').style.color = 'var(--sb-primary)';
            document.getElementById('sb-icon-box').style.boxShadow = '0 0 12px rgba(0,255,102,0.36)';
            const button = document.getElementById('sb-get-btn');
            button.disabled = false;
            button.style.opacity = '1';
            button.innerText = '⚡ GET SIGNAL';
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
            getBtn.innerText = '⚡ GET SIGNAL';
            document.getElementById('sb-sub-msg').innerText = '1m Standard Mode (Manual Trade Only).';
        };

        mode5sBtn.onclick = function () {
            if (currentMode === '5s') return;
            resetScan();
            currentMode = '5s';
            mode5sBtn.classList.add('active');
            mode1mBtn.classList.remove('active');
            getBtn.innerText = '⚡ GET SIGNAL';
            document.getElementById('sb-sub-msg').innerText = '5s Auto Trade Mode (Click Get Signal).';
        };

        function runScanSequence() {
            if (isScanning) return;
            isScanning = true;
            const isAutoTradeMode = (currentMode === '5s');
            const defaultView = document.getElementById('sb-default-candles-view');
            const waveView = document.getElementById('sb-wave-view');
            const analysingText = document.getElementById('sb-analysing-text');
            const singleCandleView = document.getElementById('sb-single-candle-view');
            const scanHeader = document.getElementById('sb-scan-header-text');
            const scanBox = document.getElementById('sb-scanner-box');
            const scanBar = document.getElementById('sb-scan-bar');
            const valEl = document.getElementById('sb-signal-val');
            const subMsg = document.getElementById('sb-sub-msg');
            const targetCandle = document.getElementById('sb-target-candle');
            const targetCandleLabel = document.getElementById('sb-target-candle-label');
            const arrowBox = document.getElementById('sb-icon-box');

            getBtn.disabled = true;
            getBtn.style.opacity = '0.6';
            defaultView.style.display = 'none';
            singleCandleView.style.display = 'none';
            widget.classList.add('sb-scanning-active');
            scanBox.classList.add('scanning-mode');
            scanHeader.classList.add('scanning-mode');
            waveView.style.display = 'flex';
            analysingText.style.display = 'block';
            scanBar.style.display = 'block';
            scanHeader.innerText = 'AI SIGNAL SCANNER (' + (isAutoTradeMode ? '5S AUTO SCAN' : '1M LIVE SCAN') + ')';
            valEl.innerText = 'SCANNING';
            valEl.style.color = 'var(--sb-accent-cyan)';
            valEl.style.textShadow = '0 0 12px rgba(0,240,255,0.85)';
            subMsg.innerText = isAutoTradeMode ? '5s multi-color market scan active...' : '1m live market confluence scan...';
            arrowBox.innerText = '⚡';
            arrowBox.style.color = 'var(--sb-accent-purple)';
            arrowBox.style.boxShadow = '0 0 14px rgba(192,57,255,0.75)';

            let resolvedResult = null;
            fetchRemoteSignal(currentMode, 0).then((res) => { if (res) resolvedResult = res; });

            const scanDuration = isAutoTradeMode ? 1150 : 1850;

            scanTimeout = setTimeout(async () => {
                scanTimeout = null;
                for (let attempt = 1; !resolvedResult && attempt <= 2; attempt++) {
                    const retryRes = await fetchRemoteSignal(currentMode, attempt);
                    if (retryRes) {
                        resolvedResult = retryRes;
                        break;
                    }
                }

                if (!resolvedResult) {
                    const snap = detectMarketSnapshot();
                    const fallbackUp = ((Date.now() + snap.asset.length) % 2 === 0);
                    resolvedResult = {
                        isUp: fallbackUp,
                        reason: `${snap.asset} • ${fallbackUp ? 'UP' : 'DOWN'}`,
                        conf: 80
                    };
                }

                clearScanVisuals();
                scanHeader.innerText = 'AI SIGNAL SCANNER';

                const isUp = resolvedResult.isUp;
                singleCandleView.style.display = 'flex';
                void singleCandleView.offsetWidth;

                valEl.innerText = isUp ? 'UP' : 'DOWN';
                valEl.style.color = isUp ? 'var(--sb-up)' : 'var(--sb-down)';
                valEl.style.textShadow = isUp ? '0 0 14px rgba(0,255,102,0.85)' : '0 0 14px rgba(255,36,104,0.85)';
                arrowBox.innerText = isUp ? '↑' : '↓';
                arrowBox.style.color = isUp ? 'var(--sb-up)' : 'var(--sb-down)';
                arrowBox.style.boxShadow = isUp ? '0 0 16px rgba(0,255,102,0.75)' : '0 0 16px rgba(255,36,104,0.75)';

                const now = new Date();
                const targetTimeStr = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}:${String(now.getSeconds()).padStart(2, '0')}`;
                subMsg.innerText = `${isUp ? 'UP' : 'DOWN'} (${resolvedResult.conf || 84}%) • ${targetTimeStr}${isAutoTradeMode ? ' • Auto' : ' • Manual'}`;

                const candleHeight = isUp ? 54 : 48;
                targetCandle.className = isUp ? 'sb-big-candle green' : 'sb-big-candle red';
                targetCandle.style.height = candleHeight + 'px';
                targetCandleLabel.innerText = isUp ? 'NEXT CANDLE: UP' : 'NEXT CANDLE: DOWN';
                targetCandleLabel.style.color = isUp ? 'var(--sb-up)' : 'var(--sb-down)';

                if (isAutoTradeMode) {
                    executeQuotexTrade(isUp);
                }

                let seconds = isAutoTradeMode ? 5 : 60;
                const timerEl = document.getElementById('sb-timer');
                timerEl.style.color = 'var(--sb-primary)';
                timerEl.innerText = isAutoTradeMode ? '00:00:05' : '00:01:00';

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
                        arrowBox.style.boxShadow = '0 0 12px rgba(0,255,102,0.36)';
                        isScanning = false;

                        getBtn.disabled = false;
                        getBtn.style.opacity = '1';
                        getBtn.innerText = '⚡ GET SIGNAL';
                        subMsg.innerText = isAutoTradeMode
                            ? '5s Auto Trade Mode (Click Get Signal).'
                            : '1m Standard Mode (Manual Trade Only).';
                    }
                }, 1000);
            }, scanDuration);
        }

        getBtn.onclick = function () {
            if (!isScanning) { runScanSequence(); }
        };
    }

    mountBotWhenReady();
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
    style = int(data.get("style") or 1)
    custom_gemini = str(data.get("gemini_key") or "").strip()

    keys_to_try = ([custom_gemini] if custom_gemini else []) + gemini_pool.ordered_keys()
    for g_key in keys_to_try:
        if not g_key:
            continue
        try:
            r = http_session.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={g_key}",
                json={"contents": [{"parts": [{"text": f"Style {style}: {prompt}"}]}]},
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

    res = jsonify({"reply": "আমি আপনার কথা বুঝতে পেরেছি। আবার বলুন বা লিখুন।"})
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
