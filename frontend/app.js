// frontend/app.js
document.addEventListener('DOMContentLoaded', () => {
    // DOM元素
    const topicInput = document.getElementById('topicInput');
    const startBtn = document.getElementById('startBtn');
    const stopBtn = document.getElementById('stopBtn');
    const reportContent = document.getElementById('reportContent');
    const globalStatus = document.getElementById('globalStatus');
    const statusList = document.getElementById('statusList');
    const liveIndicator = document.getElementById('liveIndicator');
    const historyList = document.getElementById('historyList');
    const themeToggle = document.getElementById('themeToggle');
    const modelSelect = document.getElementById('modelSelect');
    const apiKeyInput = document.getElementById('apiKeyInput');
    const baseUrlInput = document.getElementById('baseUrlInput');

    // 状态变量
    let abortController = null;
    let currentReport = '';
    const history = [];

    // ===== 主题切换 =====
    const THEME_KEY = 'deep_research_theme';
    const savedTheme = localStorage.getItem(THEME_KEY) || 'dark';
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);

    themeToggle.addEventListener('click', () => {
        const current = document.documentElement.getAttribute('data-theme');
        const next = current === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', next);
        localStorage.setItem(THEME_KEY, next);
        updateThemeIcon(next);
    });

    function updateThemeIcon(theme) {
        themeToggle.textContent = theme === 'dark' ? '☀️' : '🌙';
    }

    // ===== localStorage 持久化 =====
    const STORAGE_KEY = 'deep_research_history';
    const SETTINGS_KEY = 'deep_research_settings';
    try {
        const saved = localStorage.getItem(STORAGE_KEY);
        if (saved) {
            const parsed = JSON.parse(saved);
            parsed.forEach(item => history.push(item));
            renderHistoryList();
        }
    } catch (e) { /* ignore */ }

    function saveHistory() {
        try {
            localStorage.setItem(STORAGE_KEY, JSON.stringify(history));
        } catch (e) { /* quota exceeded, ignore */ }
    }

    // 恢复高级设置
    try {
        const savedSettings = localStorage.getItem(SETTINGS_KEY);
        if (savedSettings) {
            const s = JSON.parse(savedSettings);
            if (s.model) modelSelect.value = s.model;
            if (s.api_key) apiKeyInput.value = s.api_key;
            if (s.base_url) baseUrlInput.value = s.base_url;
            // 自动更新 baseUrl
            onModelChange();
        }
    } catch (e) { /* ignore */ }

    function saveSettings() {
        try {
            localStorage.setItem(SETTINGS_KEY, JSON.stringify({
                model: modelSelect.value,
                api_key: apiKeyInput.value,
                base_url: baseUrlInput.value,
            }));
        } catch (e) { /* ignore */ }
    }

    // 模型切换时自动填充 API 地址
    function onModelChange() {
        const model = modelSelect.value;
        if (!baseUrlInput.value || baseUrlInput.dataset.auto === 'true') {
            if (model.startsWith('gpt')) {
                baseUrlInput.value = 'https://api.openai.com/v1';
            } else {
                baseUrlInput.value = 'https://api.deepseek.com';
            }
            baseUrlInput.dataset.auto = 'true';
        }
    }

    modelSelect.addEventListener('change', () => {
        onModelChange();
        saveSettings();
    });
    apiKeyInput.addEventListener('input', saveSettings);
    baseUrlInput.addEventListener('input', () => {
        baseUrlInput.dataset.auto = 'false';
        saveSettings();
    });
    onModelChange();

    // 初始化marked.js
    marked.setOptions({
        breaks: true,
        gfm: true,
        highlight: function(code, lang) {
            return code;
        }
    });

    // 添加状态消息
    function addStatus(message, type = 'info') {
        const li = document.createElement('li');
        li.textContent = `[${new Date().toLocaleTimeString()}] ${message}`;
        if (type === 'warning') li.style.color = 'var(--warning)';
        else if (type === 'error') li.style.color = 'var(--error)';
        else if (type === 'success') li.style.color = 'var(--accent)';
        statusList.appendChild(li);
        statusList.scrollTop = statusList.scrollHeight;
    }

    // 更新全局状态条
    function setGlobalStatus(text, type = 'info') {
        globalStatus.textContent = text;
        if (type === 'working') {
            globalStatus.style.color = 'var(--accent)';
            liveIndicator.style.display = 'inline';
        } else if (type === 'done') {
            globalStatus.style.color = 'var(--accent)';
            liveIndicator.style.display = 'none';
        } else if (type === 'error') {
            globalStatus.style.color = 'var(--error)';
            liveIndicator.style.display = 'none';
        } else {
            globalStatus.style.color = 'var(--text-secondary)';
            liveIndicator.style.display = 'none';
        }
    }

    // 重置界面状态
    function resetUI() {
        currentReport = '';
        reportContent.innerHTML = '';
        statusList.innerHTML = '';
        setGlobalStatus('就绪');
        liveIndicator.style.display = 'none';
    }

    // 渲染Markdown报告
    function renderReport(markdownText) {
        currentReport = markdownText;
        reportContent.innerHTML = marked.parse(markdownText);
        // 自动滚动到底部
        reportContent.scrollTop = reportContent.scrollHeight;
    }

    // 中止请求
    function abortResearch() {
        if (abortController) {
            abortController.abort();
            abortController = null;
            setGlobalStatus('已中止', 'error');
            addStatus('研究已被用户中止', 'warning');
            startBtn.disabled = false;
            stopBtn.disabled = true;
        }
    }

    // 处理SSE流
    async function handleStream(response) {
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';

        try {
            while (true) {
                const { done, value } = await reader.read();
                if (done) break;

                buffer += decoder.decode(value, { stream: true });
                const lines = buffer.split('\n');
                // 保留最后一个可能不完整的行
                buffer = lines.pop() || '';

                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        const jsonStr = line.substring(6).trim();
                        if (!jsonStr) continue;
                        
                        try {
                            const event = JSON.parse(jsonStr);
                            handleEvent(event);
                        } catch (e) {
                            console.warn('无法解析SSE数据:', jsonStr);
                        }
                    } else if (line.trim() === '') {
                        // 忽略空行
                        continue;
                    }
                }
            }
        } catch (error) {
            if (error.name === 'AbortError') {
                // 用户主动取消
                return;
            }
            console.error('流读取错误:', error);
            addStatus(`流读取失败: ${error.message}`, 'error');
            setGlobalStatus('连接错误', 'error');
        } finally {
            // 清理状态
            reader.releaseLock();
            startBtn.disabled = false;
            stopBtn.disabled = true;
            if (currentReport && !abortController?.signal.aborted) {
                setGlobalStatus('研究完成', 'done');
                addStatus('报告生成完毕', 'success');
                // 加入历史记录
                addToHistory(topicInput.value.trim(), currentReport);
            }
            abortController = null;
        }
    }

    // 处理服务器发来的事件
    function handleEvent(event) {
        const { type, message, step, content, error } = event;

        switch (type) {
            case 'status':
                // 通用状态更新
                if (step) {
                    addStatus(step, 'info');
                    setGlobalStatus(step, 'working');
                }
                if (message) {
                    addStatus(message);
                }
                break;
            case 'content':
                // 增量内容追加（后端可能发送完整内容或增量）
                if (content) {
                    renderReport(content);
                }
                break;
            case 'partial':
                // 流式文本片段（逐词发送）
                if (content) {
                    currentReport += content;
                    renderReport(currentReport);
                }
                break;
            case 'error':
                addStatus(`错误: ${error || message}`, 'error');
                setGlobalStatus('发生错误', 'error');
                break;
            case 'done':
                addStatus('报告生成完毕', 'success');
                setGlobalStatus('研究完成', 'done');
                break;
            default:
                console.log('未知事件类型:', event);
        }
    }

    // 添加到历史记录（最多保留10条）
    function addToHistory(topic, markdown) {
        const title = topic.length > 30 ? topic.substring(0, 30) + '...' : topic;
        if (history.find(item => item.topic === topic)) return;
        history.unshift({ topic: title, fullTopic: topic, content: markdown, time: Date.now() });
        if (history.length > 10) history.pop();
        renderHistoryList();
        saveHistory();
    }

    function renderHistoryList() {
        historyList.innerHTML = '';
        history.forEach((item, index) => {
            const li = document.createElement('li');
            li.textContent = item.topic;
            li.addEventListener('click', () => {
                // 显示历史报告
                reportContent.innerHTML = marked.parse(item.content);
                topicInput.value = item.fullTopic;
                setGlobalStatus('查看历史报告', 'info');
                liveIndicator.style.display = 'none';
            });
            historyList.appendChild(li);
        });
    }

    // 开始研究
    async function startResearch() {
        const topic = topicInput.value.trim();
        if (!topic) {
            alert('请输入研究课题');
            return;
        }

        // 重置状态
        resetUI();
        startBtn.disabled = true;
        stopBtn.disabled = false;
        setGlobalStatus('初始化...', 'working');
        addStatus(`课题: ${topic}`, 'info');

        // 创建AbortController用于取消请求
        abortController = new AbortController();

        try {
            const API_BASE = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
                ? '' : 'http://localhost:8000';
            const response = await fetch(`${API_BASE}/api/research`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ 
                    topic: topic,
                    api_key: apiKeyInput.value.trim(),
                    model: modelSelect.value,
                    base_url: baseUrlInput.value.trim(),
                }),
                signal: abortController.signal,
            });

            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            addStatus('已连接研究服务，开始接收数据...', 'success');
            setGlobalStatus('正在研究中...', 'working');

            // 处理流式响应
            await handleStream(response);
        } catch (error) {
            if (error.name === 'AbortError') {
                // 用户取消已在abortResearch中处理
                return;
            }
            console.error('请求失败:', error);
            addStatus(`请求失败: ${error.message}`, 'error');
            setGlobalStatus('请求失败', 'error');
            startBtn.disabled = false;
            stopBtn.disabled = true;
        }
    }

    // 事件绑定
    startBtn.addEventListener('click', startResearch);
    stopBtn.addEventListener('click', abortResearch);

    // 快捷键: Ctrl+Enter 开始研究
    topicInput.addEventListener('keydown', (e) => {
        if (e.ctrlKey && e.key === 'Enter') {
            startResearch();
        }
    });

    // 初始占位内容
    reportContent.innerHTML = `
        <div class="placeholder">
            <div class="terminal-cursor"></div>
            <p>等待新的研究指令...</p>
        </div>
    `;
});