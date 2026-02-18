'use strict';

/**
 * AI Business Agent — Embeddable Chat Widget
 * A self-contained chat widget that connects to the FastAPI backend.
 *
 * Usage:
 * <script src="http://localhost:8000/widget/widget.js"
 *         data-color="#1B5E20"
 *         data-accent="#F9A825"
 *         data-position="bottom-right"
 *         data-lang="en"
 *         data-api-url="http://localhost:8000">
 * </script>
 */

(function() {
    var script = document.currentScript;
    var config = {
        color: script.getAttribute('data-color') || '#1B5E20',
        accent: script.getAttribute('data-accent') || '#F9A825',
        position: script.getAttribute('data-position') || 'bottom-right',
        lang: script.getAttribute('data-lang') || 'en',
        apiUrl: script.getAttribute('data-api-url') || 'http://localhost:8000',
        greeting: script.getAttribute('data-greeting') || null,
    };

    var history = [];
    var isOpen = false;

    // --- Inject Styles ---
    var style = document.createElement('style');
    style.textContent =
        '.aba-bubble { position:fixed; ' + (config.position.includes('right') ? 'right' : 'left') + ':20px; bottom:20px; width:60px; height:60px; border-radius:50%; background:' + config.color + '; color:#fff; display:flex; align-items:center; justify-content:center; cursor:pointer; box-shadow:0 4px 16px rgba(0,0,0,.25); z-index:9998; border:none; font-size:24px; transition:transform .2s; }' +
        '.aba-bubble:hover { transform:scale(1.1); }' +
        '.aba-window { position:fixed; ' + (config.position.includes('right') ? 'right' : 'left') + ':20px; bottom:90px; width:360px; max-width:calc(100vw - 40px); height:500px; max-height:calc(100vh - 120px); background:#fff; border-radius:16px; box-shadow:0 8px 32px rgba(0,0,0,.2); z-index:9999; display:none; flex-direction:column; overflow:hidden; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; }' +
        '.aba-window.open { display:flex; }' +
        '.aba-header { background:' + config.color + '; color:#fff; padding:14px 16px; display:flex; align-items:center; justify-content:space-between; }' +
        '.aba-header-title { font-weight:600; font-size:15px; }' +
        '.aba-close { background:none; border:none; color:#fff; font-size:20px; cursor:pointer; opacity:.8; }' +
        '.aba-close:hover { opacity:1; }' +
        '.aba-messages { flex:1; overflow-y:auto; padding:12px; display:flex; flex-direction:column; gap:10px; }' +
        '.aba-msg { max-width:85%; padding:10px 14px; border-radius:12px; font-size:14px; line-height:1.5; word-wrap:break-word; }' +
        '.aba-msg--user { align-self:flex-end; background:' + config.color + '; color:#fff; border-bottom-right-radius:4px; }' +
        '.aba-msg--bot { align-self:flex-start; background:#f0f0f0; color:#333; border-bottom-left-radius:4px; }' +
        '.aba-input-area { display:flex; gap:8px; padding:10px 12px; border-top:1px solid #eee; }' +
        '.aba-input { flex:1; border:1px solid #ddd; border-radius:8px; padding:8px 12px; font-size:14px; outline:none; font-family:inherit; }' +
        '.aba-input:focus { border-color:' + config.color + '; }' +
        '.aba-send { background:' + config.accent + '; color:#1a1a1a; border:none; border-radius:8px; padding:8px 14px; cursor:pointer; font-weight:600; font-size:14px; }' +
        '.aba-send:hover { filter:brightness(1.1); }' +
        '.aba-send:disabled { opacity:.5; cursor:not-allowed; }' +
        '.aba-typing { display:inline-flex; gap:4px; padding:4px 0; }' +
        '.aba-typing span { width:6px; height:6px; background:#999; border-radius:50%; animation:aba-bounce 1.4s infinite both; }' +
        '.aba-typing span:nth-child(2) { animation-delay:.2s; }' +
        '.aba-typing span:nth-child(3) { animation-delay:.4s; }' +
        '@keyframes aba-bounce { 0%,80%,100%{transform:scale(0)} 40%{transform:scale(1)} }';
    document.head.appendChild(style);

    // --- Create Elements ---
    var bubble = document.createElement('button');
    bubble.className = 'aba-bubble';
    bubble.textContent = '\uD83D\uDCAC';
    bubble.setAttribute('aria-label', config.lang === 'es' ? 'Abrir chat' : 'Open chat');
    document.body.appendChild(bubble);

    var chatWindow = document.createElement('div');
    chatWindow.className = 'aba-window';

    var headerTitle = config.lang === 'es' ? 'Chat con nosotros' : 'Chat with us';
    var placeholder = config.lang === 'es' ? 'Escribe tu mensaje...' : 'Type your message...';
    var sendLabel = config.lang === 'es' ? 'Enviar' : 'Send';

    // Build chat window with safe DOM methods
    var header = document.createElement('div');
    header.className = 'aba-header';
    var titleSpan = document.createElement('span');
    titleSpan.className = 'aba-header-title';
    titleSpan.textContent = headerTitle;
    var closeBtn = document.createElement('button');
    closeBtn.className = 'aba-close';
    closeBtn.setAttribute('aria-label', 'Close');
    closeBtn.textContent = '\u00D7';
    header.appendChild(titleSpan);
    header.appendChild(closeBtn);

    var messagesEl = document.createElement('div');
    messagesEl.className = 'aba-messages';

    var inputArea = document.createElement('div');
    inputArea.className = 'aba-input-area';
    var inputEl = document.createElement('input');
    inputEl.type = 'text';
    inputEl.className = 'aba-input';
    inputEl.placeholder = placeholder;
    inputEl.autocomplete = 'off';
    var sendBtn = document.createElement('button');
    sendBtn.className = 'aba-send';
    sendBtn.textContent = sendLabel;
    inputArea.appendChild(inputEl);
    inputArea.appendChild(sendBtn);

    chatWindow.appendChild(header);
    chatWindow.appendChild(messagesEl);
    chatWindow.appendChild(inputArea);
    document.body.appendChild(chatWindow);

    // --- Event Handlers ---
    bubble.addEventListener('click', function() {
        isOpen = !isOpen;
        chatWindow.classList.toggle('open', isOpen);
        bubble.style.display = isOpen ? 'none' : 'flex';
        if (isOpen) {
            inputEl.focus();
            if (messagesEl.children.length === 0) {
                var greetingText = config.greeting ||
                    (config.lang === 'es' ? 'Hola! En que puedo ayudarle?' : 'Hello! How can I help you?');
                addMessage(greetingText, 'bot');
            }
        }
    });

    closeBtn.addEventListener('click', function() {
        isOpen = false;
        chatWindow.classList.remove('open');
        bubble.style.display = 'flex';
    });

    sendBtn.addEventListener('click', sendMessage);
    inputEl.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // --- Functions ---
    function addMessage(text, role) {
        var msg = document.createElement('div');
        msg.className = 'aba-msg aba-msg--' + (role === 'user' ? 'user' : 'bot');
        msg.textContent = text;
        messagesEl.appendChild(msg);
        messagesEl.scrollTop = messagesEl.scrollHeight;
        return msg;
    }

    function addTyping() {
        var msg = document.createElement('div');
        msg.className = 'aba-msg aba-msg--bot';
        msg.id = 'aba-typing';
        var dots = document.createElement('div');
        dots.className = 'aba-typing';
        for (var i = 0; i < 3; i++) {
            dots.appendChild(document.createElement('span'));
        }
        msg.appendChild(dots);
        messagesEl.appendChild(msg);
        messagesEl.scrollTop = messagesEl.scrollHeight;
    }

    function removeTyping() {
        var el = document.getElementById('aba-typing');
        if (el) el.remove();
    }

    function sendMessage() {
        var text = inputEl.value.trim();
        if (!text) return;

        inputEl.value = '';
        sendBtn.disabled = true;
        addMessage(text, 'user');
        history.push({ role: 'user', content: text });
        addTyping();

        fetch(config.apiUrl + '/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                message: text,
                history: history.slice(0, -1),
            }),
        })
        .then(function(res) {
            if (!res.ok) throw new Error('API error: ' + res.status);
            return res.json();
        })
        .then(function(data) {
            removeTyping();
            var responseText = data.response || 'No response';
            addMessage(responseText, 'bot');
            history.push({ role: 'assistant', content: responseText });
        })
        .catch(function(err) {
            removeTyping();
            var errorMsg = config.lang === 'es'
                ? 'Lo siento, hubo un error. Por favor intente de nuevo.'
                : 'Sorry, there was an error. Please try again.';
            addMessage(errorMsg, 'bot');
            console.error('Chat widget error:', err);
        })
        .finally(function() {
            sendBtn.disabled = false;
            inputEl.focus();
        });
    }
})();
