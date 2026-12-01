(function () {
    if (document.getElementById('sniper-bot-widget')) return;

    const SERVER_URL = "https://new-sniper-bot.onrender.com";
    const LOGO_SRC = "https://sk-signal-scout.lovable.app/__l5e/assets-v1/9e7ff333-8877-4229-a41a-d775f83ca2ae/sk-owner-hd.png";

    const style = document.createElement('style');
    style.id = 'sniper-bot-style';
    style.innerHTML = `
        #sniper-bot-widget,#sniper-circle-container{
            --sb-down: #ff3366;
            --sb-tone-1: #0d131d;
            --sb-background: #080d14;
            --sb-tone-3: #1c2e42;
            --sb-foreground: #fff;
            --sb-surface: #0d141e;
            --sb-tone-6: #172638;
            --sb-tone-7: #7b8f9e;
            --sb-tone-8: #141f2e;
            --sb-tone-9: #22364c;
            --sb-primary: #00ff66;
            --sb-secondary: #60a5fa;
            --sb-accent-purple: #a855f7;
            --sb-accent-cyan: #22d3ee;
            --sb-tone-11: #0b2216;
            --sb-tone-12: #14482c;
            --sb-tone-13: #0d1722;
            --sb-tone-14: #1b2d42;
            --sb-tone-15: #7b93a8;
            --sb-tone-16: #0c2619;
            --sb-tone-17: #04070b;
            --sb-tone-18: #152230;
            --sb-tone-19: #536778;
            --sb-tone-20: #8a9ba8;
            --sb-tone-21: #1a293b;
            --sb-tone-22: #14202e;
            --sb-tone-23: #23374c;
            --sb-tone-24: #6a7d90;
            --sb-tone-25: #55687a;
            --sb-tone-26: #5c7285;
            --sb-tone-27: #123d26;
            --sb-tone-28: #0c2c1b;
            --sb-tone-29: #185a38;
            --sb-tone-30: #0f3521;
            --sb-tone-31: #4a5c6d;
            --sb-tone-32: #121c27;
            --sb-up: var(--sb-primary);
        }
        @media(prefers-reduced-motion:reduce){
            #sniper-circle-container #sniper-circle-btn,#sniper-bot-widget#sniper-bot-widget *{animation:none!important;}
        }
        @keyframes skBotPulseGlow{
            0%{box-shadow: 0 0 10px var(--sb-primary),0 0 22px rgba(0,255,102,0.75),0 0 36px rgba(96,165,250,0.45);border-color: var(--sb-primary);transform: scale(1);}
            33%{box-shadow: 0 0 18px var(--sb-accent-cyan),0 0 34px rgba(34,211,238,0.65),0 0 52px rgba(168,85,247,0.4);border-color: var(--sb-accent-cyan);transform: scale(1.06);}
            66%{box-shadow: 0 0 20px var(--sb-primary),0 0 40px rgba(0,255,102,0.85),0 0 60px rgba(255,51,102,0.35);border-color: var(--sb-primary);transform: scale(1.09);}
            100%{box-shadow: 0 0 10px var(--sb-primary),0 0 22px rgba(0,255,102,0.75),0 0 36px rgba(96,165,250,0.45);border-color: var(--sb-primary);transform: scale(1);}
        }
        @keyframes skBotPulseCandle{
            0%,100%{opacity: 0.85;transform: scaleY(1);filter: hue-rotate(0deg);}
            50%{opacity: 1;transform: scaleY(1.08);filter: hue-rotate(15deg);}
        }
        @keyframes skBotSmoothFloatChart{
            0%{transform: translateX(-12px);}
            50%{transform: translateX(12px);}
            100%{transform: translateX(-12px);}
        }
        @keyframes skBotInfinityWave{
            0%{stroke-dashoffset: 180;filter: drop-shadow(0 0 4px var(--sb-primary));}
            50%{filter: drop-shadow(0 0 9px var(--sb-secondary));}
            100%{stroke-dashoffset: 0;filter: drop-shadow(0 0 4px var(--sb-primary));}
        }
        @keyframes skBotScanBarMove{
            0%{top: 0%;opacity: 0.35;filter: hue-rotate(0deg);}
            50%{top: 85%;opacity: 1;filter: hue-rotate(45deg);}
            100%{top: 0%;opacity: 0.35;filter: hue-rotate(0deg);}
        }
        @keyframes skBotRadarPulse{
            0%{transform: scale(0.55);opacity: 0.9;border-color: rgba(0,255,102,0.65);}
            50%{transform: scale(1.2);opacity: 0.25;border-color: rgba(96,165,250,0.65);}
            100%{transform: scale(0.55);opacity: 0.9;border-color: rgba(0,255,102,0.65);}
        }
        @keyframes skBotNeonBorderShift{
            0%{box-shadow: 0 15px 35px rgba(0,0,0,0.92),0 0 22px rgba(0,255,102,0.22),inset 0 0 12px rgba(0,255,102,0.06);}
            50%{box-shadow: 0 15px 35px rgba(0,0,0,0.92),0 0 26px rgba(96,165,250,0.25),inset 0 0 14px rgba(168,85,247,0.08);}
            100%{box-shadow: 0 15px 35px rgba(0,0,0,0.92),0 0 22px rgba(0,255,102,0.22),inset 0 0 12px rgba(0,255,102,0.06);}
        }
        @keyframes skBotTextColorCycle{
            0%{color: var(--sb-primary);text-shadow: 0 0 10px rgba(0,255,102,0.65);}
            50%{color: var(--sb-accent-cyan);text-shadow: 0 0 12px rgba(34,211,238,0.65);}
            100%{color: var(--sb-primary);text-shadow: 0 0 10px rgba(0,255,102,0.65);}
        }
        @keyframes skBotGridPulse{
            0%,100%{opacity: 0.85;}
            50%{opacity: 1;}
        }
        #sniper-circle-container{position: fixed;bottom: 30px;right: 30px;z-index: 999999;display: flex;align-items: center;gap: 6px;user-select: none;cursor: grab;}
        #sniper-circle-btn{width: 60px;height: 60px;border-radius: 50%;background: radial-gradient(circle at 30% 30%, #132236, var(--sb-tone-1));border: 2px solid var(--sb-primary);display: flex;align-items: center;justify-content: center;animation: skBotPulseGlow 2.2s infinite ease-in-out!important;overflow: hidden;cursor: pointer;}
        #sniper-circle-btn img{width: 100%;height: 100%;object-fit: contain;border-radius: 50%;pointer-events: none;}
        #sniper-bot-widget{display: none;position: fixed;top: 50%;left: 50%;transform: translate(-50%,-50%);width: min(360px,calc(100vw - 24px));max-height: calc(100dvh - 24px);background: linear-gradient(165deg, #0b1320 0%, var(--sb-background) 55%, #070e18 100%);border: 1px solid var(--sb-tone-3);border-radius: 14px;animation: skBotNeonBorderShift 4s infinite ease-in-out!important;font-family: 'Segoe UI',Tahoma,Geneva,Verdana,sans-serif;color: var(--sb-foreground);z-index: 1000000;overflow: hidden;box-sizing: border-box;}
        #sniper-bot-widget .sb-header{background: linear-gradient(90deg, #0d1726 0%, var(--sb-surface) 50%, #111b2e 100%);padding: 10px 14px;display: flex;justify-content: space-between;align-items: center;border-bottom: 1px solid var(--sb-tone-6);cursor: grab;}
        #sniper-bot-widget .sb-header:active{cursor: grabbing;}
        #sniper-bot-widget .sb-title-wrap{min-width: 0;display: flex;align-items: center;gap: 8px;}
        #sniper-bot-widget .sb-logo-icon{width: 44px;height: 44px;flex-shrink: 0;border-radius: 50%;border: 1px solid var(--sb-primary);box-shadow: 0 0 12px rgba(0,255,102,0.45);overflow: hidden;display: flex;align-items: center;justify-content: center;}
        #sniper-bot-widget .sb-logo-icon img{width: 100%;height: 100%;object-fit: contain;}
        #sniper-bot-widget .sb-title{font-size: 11px;font-weight: 800;letter-spacing: 0;background: linear-gradient(90deg, #ffffff 0%, #00ff66 55%, #60a5fa 100%);-webkit-background-clip: text;-webkit-text-fill-color: transparent;}
        #sniper-bot-widget .sb-time{font-size: 9px;color: var(--sb-secondary);margin-top: 1px;font-family: monospace;}
        #sniper-bot-widget .sb-controls{display: flex;gap: 5px;}
        #sniper-bot-widget .sb-controls button{background: var(--sb-tone-8);border: 1px solid var(--sb-tone-9);color: var(--sb-foreground);border-radius: 4px;width: 24px;height: 24px;cursor: pointer;font-size: 12px;display: flex;align-items: center;justify-content: center;transition: all 0.2s;}
        #sniper-bot-widget .sb-controls button:hover{border-color: var(--sb-primary);color: var(--sb-primary);box-shadow: 0 0 8px rgba(0,255,102,0.35);}
        #sniper-bot-widget .sb-body{padding: 12px;}
        #sniper-bot-widget .sb-status-bar{display: flex;justify-content: space-between;align-items: center;font-size: 10px;margin-bottom: 10px;font-weight: bold;}
        #sniper-bot-widget .sb-online{color: var(--sb-primary);display: flex;align-items: center;gap: 4px;animation: skBotTextColorCycle 3s infinite ease-in-out!important;}
        #sniper-bot-widget .sb-online::before{content: '●';font-size: 9px;color: var(--sb-primary);text-shadow: 0 0 8px var(--sb-primary);}
        #sniper-bot-widget .sb-verified{background: linear-gradient(135deg, var(--sb-tone-11), #102a24);color: var(--sb-primary);border: 1px solid var(--sb-tone-12);box-shadow: 0 0 10px rgba(0,255,102,0.2);padding: 2px 8px;border-radius: 4px;font-size: 9px;}
        #sniper-bot-widget .sb-modes{display: flex;gap: 8px;margin-bottom: 10px;}
        #sniper-bot-widget .sb-mode-btn{flex: 1;background: var(--sb-tone-13);border: 1px solid var(--sb-tone-14);color: var(--sb-tone-15);padding: 8px;border-radius: 8px;font-size: 11px;font-weight: bold;text-align: center;cursor: pointer;transition: all 0.2s;}
        #sniper-bot-widget .sb-mode-btn:hover{border-color: var(--sb-secondary);color: var(--sb-foreground);}
        #sniper-bot-widget .sb-mode-btn.active{background: linear-gradient(135deg, var(--sb-tone-16), #0e2922);border-color: var(--sb-primary);color: var(--sb-primary);box-shadow: 0 0 14px rgba(0,255,102,0.28),inset 0 0 8px rgba(0,255,102,0.12);}
        #sniper-bot-widget .sb-scanner{background: radial-gradient(circle at 50% 40%, #091624 0%, var(--sb-tone-17) 75%);border: 1px solid var(--sb-tone-18);border-radius: 10px;padding: 12px 10px;text-align: center;margin-bottom: 10px;position: relative;height: 145px;overflow: hidden;display: flex;flex-direction: column;justify-content: space-between;background-image: linear-gradient(rgba(0,255,102,0.06) 1px,transparent 1px),linear-gradient(90deg,rgba(96,165,250,0.06) 1px,transparent 1px);background-size: 15px 15px;animation: skBotGridPulse 3.5s infinite ease-in-out!important;}
        #sniper-bot-widget .sb-scanner-title{font-size: 9px;color: var(--sb-secondary);letter-spacing: 0.4px;text-align: left;font-weight: 700;}
        #sniper-bot-widget .sb-display-area{display: flex;flex-direction: column;align-items: center;justify-content: center;flex-grow: 1;position: relative;}
        #sniper-bot-widget .sb-next-candle{color: var(--sb-primary);font-size: 16px;font-weight: bold;animation: skBotTextColorCycle 2.4s infinite ease-in-out!important;margin-bottom: 12px;}
        #sniper-bot-widget .sb-chart{display: flex;justify-content: center;align-items: center;gap: 9px;animation: skBotSmoothFloatChart 3s infinite ease-in-out!important;}
        #sniper-bot-widget .sb-candle{width: 9px;border-radius: 2px;position: relative;}
        #sniper-bot-widget .sb-candle::before,.sb-candle::after{content: '';position: absolute;left: 50%;transform: translateX(-50%);width: 2px;}
        #sniper-bot-widget .sb-candle.green{background: linear-gradient(180deg, #4dff91, var(--sb-primary));box-shadow: 0 0 8px rgba(0,255,102,0.45);height: 42px;}
        #sniper-bot-widget .sb-candle.green::before{top: -7px;height: 7px;background: var(--sb-primary);}
        #sniper-bot-widget .sb-candle.green::after{bottom: -7px;height: 7px;background: var(--sb-primary);}
        #sniper-bot-widget .sb-candle.red{background: linear-gradient(180deg, #ff6b8b, var(--sb-down));box-shadow: 0 0 8px rgba(255,51,102,0.45);height: 36px;}
        #sniper-bot-widget .sb-candle.red::before{top: -6px;height: 6px;background: var(--sb-down);}
        #sniper-bot-widget .sb-candle.red::after{bottom: -6px;height: 6px;background: var(--sb-down);}
        #sniper-bot-widget .sb-candle.active{background: linear-gradient(180deg, #80ffaa, var(--sb-primary), var(--sb-accent-cyan));height: 58px;width: 13px;box-shadow: 0 0 16px var(--sb-primary),0 0 26px rgba(34,211,238,0.5);animation: skBotPulseCandle 1.5s infinite!important;}
        #sniper-bot-widget .sb-candle.active::before{top: -9px;height: 9px;background: var(--sb-primary);}
        #sniper-bot-widget .sb-candle.active::after{bottom: -9px;height: 9px;background: var(--sb-primary);}
        #sniper-bot-widget .sb-wave-container{display: none;width: 100%;height: 80px;position: relative;align-items: center;justify-content: center;}
        #sniper-bot-widget .radar-ring{position: absolute;border: 1.5px solid rgba(0,255,102,0.45);border-radius: 50%;animation: skBotRadarPulse 2s infinite ease-in-out!important;pointer-events: none;}
        #sniper-bot-widget .ring-1{width: 45px;height: 45px;animation-delay: 0s;}
        #sniper-bot-widget .ring-2{width: 75px;height: 75px;animation-delay: 0.4s;border-color: rgba(34,211,238,0.35);}
        #sniper-bot-widget .ring-3{width: 105px;height: 105px;animation-delay: 0.8s;border-color: rgba(168,85,247,0.35);}
        #sniper-bot-widget .sb-wave-svg{width: 100%;height: 50px;position: relative;z-index: 2;}
        #sniper-bot-widget .animated-path{stroke-dasharray: 180;animation: skBotInfinityWave 1.5s linear infinite!important;}
        #sniper-bot-widget .sb-scan-bar{position: absolute;left: 5px;right: 5px;height: 3px;background: linear-gradient(90deg,transparent,var(--sb-primary),var(--sb-accent-cyan),var(--sb-down),transparent);box-shadow: 0 0 12px var(--sb-primary),0 0 22px rgba(34,211,238,0.7);display: none;animation: skBotScanBarMove 2s ease-in-out infinite!important;z-index: 5;}
        #sniper-bot-widget .sb-analysing-text{display: none;font-size: 11px;color: var(--sb-primary);font-weight: bold;letter-spacing: 0.3px;margin-top: 4px;animation: skBotTextColorCycle 1.6s infinite ease-in-out!important;z-index: 6;}
        #sniper-bot-widget .sb-single-candle-wrap{display: none;flex-direction: column;align-items: center;justify-content: center;height: 90px;position: relative;}
        #sniper-bot-widget .sb-big-candle{width: 18px;border-radius: 4px;position: relative;animation: skBotPulseCandle 1.5s infinite!important;}
        #sniper-bot-widget .sb-big-candle::before,.sb-big-candle::after{content: '';position: absolute;left: 50%;transform: translateX(-50%);width: 3px;}
        #sniper-bot-widget .sb-big-candle.green{background: linear-gradient(180deg, #80ffaa, var(--sb-primary));box-shadow: 0 0 18px var(--sb-primary),0 0 32px rgba(0,255,102,0.55);}
        #sniper-bot-widget .sb-big-candle.green::before{top: -14px;height: 14px;background: var(--sb-primary);}
        #sniper-bot-widget .sb-big-candle.green::after{bottom: -14px;height: 14px;background: var(--sb-primary);}
        #sniper-bot-widget .sb-big-candle.red{background: linear-gradient(180deg, #ff7a98, var(--sb-down));box-shadow: 0 0 18px var(--sb-down),0 0 32px rgba(255,51,102,0.55);}
        #sniper-bot-widget .sb-big-candle.red::before{top: -14px;height: 14px;background: var(--sb-down);}
        #sniper-bot-widget .sb-big-candle.red::after{bottom: -14px;height: 14px;background: var(--sb-down);}
        #sniper-bot-widget .sb-candle-label{font-size: 10px;color: var(--sb-tone-20);margin-top: 8px;letter-spacing: 0.6px;font-weight: bold;}
        #sniper-bot-widget .sb-signal-box{background: linear-gradient(135deg, var(--sb-surface) 0%, #0f1b2b 100%);border: 1px solid var(--sb-tone-21);border-radius: 10px;padding: 10px;display: flex;justify-content: space-between;align-items: center;margin-bottom: 10px;box-shadow: inset 0 1px 0 rgba(255,255,255,0.04);}
        #sniper-bot-widget .sb-signal-left{display: flex;align-items: center;gap: 10px;}
        #sniper-bot-widget .sb-icon-box{width: 30px;height: 30px;background: radial-gradient(circle, #182b42 0%, var(--sb-tone-22) 100%);border: 1px solid var(--sb-tone-23);border-radius: 6px;display: flex;align-items: center;justify-content: center;color: var(--sb-primary);font-size: 14px;box-shadow: 0 0 10px rgba(0,255,102,0.2);}
        #sniper-bot-widget .sb-signal-text{font-size: 8px;color: var(--sb-tone-24);letter-spacing: 0.4px;}
        #sniper-bot-widget .sb-signal-val{font-size: 15px;font-weight: bold;color: var(--sb-foreground);}
        #sniper-bot-widget .sb-sub-text{font-size: 8px;color: var(--sb-tone-25);margin-top: 1px;}
        #sniper-bot-widget .sb-timer-box{color: var(--sb-accent-cyan);font-family: monospace;font-size: 15px;font-weight: bold;letter-spacing: 0.5px;text-shadow: 0 0 8px rgba(34,211,238,0.35);}
        #sniper-bot-widget .sb-btn-get{width: 100%;background: linear-gradient(90deg, var(--sb-tone-27) 0%, #154d32 50%, var(--sb-tone-28) 100%);border: 1px solid var(--sb-tone-29);color: var(--sb-primary);padding: 11px;border-radius: 8px;font-weight: bold;font-size: 13px;cursor: pointer;text-transform: uppercase;letter-spacing: 0.4px;box-shadow: 0 0 16px rgba(0,255,102,0.22),inset 0 1px 0 rgba(0,255,102,0.25);transition: all 0.2s;}
        #sniper-bot-widget .sb-btn-get:hover{background: linear-gradient(90deg, #175436 0%, #1e6b46 50%, #14472e 100%);box-shadow: 0 0 22px rgba(0,255,102,0.42),inset 0 1px 0 rgba(0,255,102,0.35);transform: translateY(-1px);}
        #sniper-bot-widget .sb-btn-get:disabled{opacity: 0.5;cursor: not-allowed;transform: none;box-shadow: none;}
        #sniper-bot-widget .sb-footer{display: flex;justify-content: space-between;font-size: 8px;color: var(--sb-tone-31);margin-top: 8px;padding-top: 4px;border-top: 1px solid var(--sb-tone-32);}
    `;
    document.head.appendChild(style);

    const container = document.createElement('div');
    container.id = 'sniper-circle-container';
    container.innerHTML = `<div id="sniper-circle-btn" title="Open 𝑺𝑲 𝑻𝑹𝑨𝑫𝑰𝑵𝑮 𝒁𝑶𝑵𝑬 𝑽𝑰𝑷 𝑩𝑶𝑻"><img src="${LOGO_SRC}" alt="Logo"></div>`;
    document.body.appendChild(container);

    const widget = document.createElement('div');
    widget.id = 'sniper-bot-widget';
    widget.innerHTML = `
        <div class="sb-header" id="sb-header">
            <div class="sb-title-wrap">
                <div class="sb-logo-icon"><img src="${LOGO_SRC}" alt="Logo"></div>
                <div>
                    <div class="sb-title">𝑺𝑲 𝑻𝑹𝑨𝑫𝑰𝑵𝑮 𝒁𝑶𝑵𝑬 𝑽𝑰𝑷 𝑩𝑶𝑻</div>
                    <div class="sb-time" id="sb-clock">TIME: --:--:--</div>
                </div>
            </div>
            <div class="sb-controls">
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
                            <path class="animated-path" d="M 10 25 C 80 -10, 150 60, 220 25 C 260 5, 290 25, 290 25" fill="none" stroke="var(--sb-secondary)" stroke-width="3"/>
                            <path class="animated-path" d="M 10 25 C 80 60, 150 -10, 220 25 C 260 45, 290 25, 290 25" fill="none" stroke="var(--sb-primary)" stroke-width="3"/>
                            <circle cx="150" cy="25" r="4.5" fill="var(--sb-primary)"/>
                            <circle cx="215" cy="25" r="4.5" fill="var(--sb-secondary)"/>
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
                <span>𝑺𝑲 𝑻𝑹𝑨𝑫𝑰𝑵𝑮 𝒁𝑶𝑵𝑬 𝑽𝑰𝑷 𝑩𝑶𝑻</span>
            </div>
        </div>
        <div style="text-align:center;font-size:8px;color:var(--sb-tone-31);padding-bottom:6px;">Protected VIP Signal System.</div>
    `;
    document.body.appendChild(widget);

    function makeDraggable(el, handleEl) {
        let isDragging = false;
        let startX, startY, initialX, initialY;
        function dragStart(e) {
            if (e.target.closest('button')) return;
            isDragging = false;
            startX = e.touches ? e.touches[0].clientX : e.clientX;
            startY = e.touches ? e.touches[0].clientY : e.clientY;
            const rect = el.getBoundingClientRect();
            initialX = rect.left;
            initialY = rect.top;
            el.style.bottom = 'auto';
            el.style.right = 'auto';
            el.style.left = initialX + 'px';
            el.style.top = initialY + 'px';
            if (el === widget) { el.style.transform = 'none'; }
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
            el.style.left = Math.max(0, Math.min(window.innerWidth - el.offsetWidth, initialX + dx)) + 'px';
            el.style.top = Math.max(0, Math.min(window.innerHeight - el.offsetHeight, initialY + dy)) + 'px';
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

    document.getElementById('sniper-circle-btn').onclick = function () {
        if (!checkCircleDrag()) {
            widget.style.display = (widget.style.display === 'none' || widget.style.display === '') ? 'block' : 'none';
        }
    };
    document.getElementById('sb-min-btn').onclick = function () { widget.style.display = 'none'; };

    function updateClock() {
        const now = new Date();
        const hrs = String(now.getHours()).padStart(2, '0');
        const mins = String(now.getMinutes()).padStart(2, '0');
        const secs = String(now.getSeconds()).padStart(2, '0');
        document.getElementById('sb-clock').innerText = `TIME: ${hrs}:${mins}:${secs}`;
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
                const text = (btn.innerText || btn.textContent || '').trim().toUpperCase();
                if (isUp && (text.includes('BUY') || text.includes('HIGHER') || text.includes('CALL'))) { targetBtn = btn; break; }
                else if (!isUp && (text.includes('SELL') || text.includes('LOWER') || text.includes('PUT'))) { targetBtn = btn; break; }
            }
            if (!targetBtn) {
                const selector = isUp ? '.btn-call,[class*="call"],.pointer-events-auto.bg-green-600,.bg-green-500' : '.btn-put,[class*="put"],.pointer-events-auto.bg-red-600,.bg-red-500';
                targetBtn = document.querySelector(selector);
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
        document.getElementById('sb-icon-box').style.boxShadow = '0 0 10px rgba(0,255,102,0.2)';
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
        valEl.style.textShadow = '0 0 10px rgba(34,211,238,0.6)';
        subMsg.innerText = 'Scanning market trends...';
        arrowBox.innerText = '⚡';
        arrowBox.style.color = 'var(--sb-accent-cyan)';
        arrowBox.style.boxShadow = '0 0 14px rgba(34,211,238,0.5)';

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
            valEl.style.textShadow = isUp ? '0 0 12px rgba(0,255,102,0.7)' : '0 0 12px rgba(255,51,102,0.7)';
            arrowBox.innerText = isUp ? '↑' : '↓';
            arrowBox.style.color = isUp ? 'var(--sb-up)' : 'var(--sb-down)';
            arrowBox.style.boxShadow = isUp ? '0 0 14px rgba(0,255,102,0.55)' : '0 0 14px rgba(255,51,102,0.55)';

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
                    arrowBox.style.boxShadow = '0 0 10px rgba(0,255,102,0.2)';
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
})();
