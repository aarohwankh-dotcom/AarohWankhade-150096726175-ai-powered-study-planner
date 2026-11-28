"""Custom CSS design system for StudyPilot AI.
Inspired by Notion, Linear, Apple Calendar, and modern SaaS educational platforms.
Replicates the ultra-sleek obsidian glassmorphism aesthetic.
"""

CUSTOM_CSS = """
<style>
/* Font import */
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* Background & Canvas */
.stApp {
    background-color: #0b0f19;
    background-image: 
        radial-gradient(at 0% 0%, rgba(30, 41, 59, 0.4) 0px, transparent 50%),
        radial-gradient(at 100% 0%, rgba(49, 46, 129, 0.25) 0px, transparent 50%),
        radial-gradient(at 50% 100%, rgba(15, 23, 42, 0.6) 0px, transparent 50%);
    color: #e2e8f0;
}

/* Top Showcase Bar */
.top-showcase-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: rgba(17, 24, 39, 0.7);
    backdrop-filter: blur(16px);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    padding: 0.85rem 1.5rem;
    margin-bottom: 1.5rem;
}

.top-brand {
    display: flex;
    align-items: center;
    gap: 0.75rem;
}

.top-brand-title {
    font-size: 1.25rem;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.02em;
}

.top-brand-sub {
    color: #94a3b8;
    font-size: 0.9rem;
    font-weight: 400;
    margin-left: 0.35rem;
}

.user-profile-badge {
    display: flex;
    align-items: center;
    gap: 0.85rem;
    background: rgba(30, 41, 59, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.08);
    padding: 0.4rem 0.9rem 0.4rem 0.6rem;
    border-radius: 9999px;
}

.user-avatar-circle {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    background: linear-gradient(135deg, #6366f1, #a855f7);
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    color: #ffffff;
    font-size: 0.85rem;
}

.user-name-text {
    font-size: 0.88rem;
    font-weight: 700;
    color: #ffffff;
    line-height: 1.1;
}

.user-dept-text {
    font-size: 0.72rem;
    color: #94a3b8;
}

/* Top Stat Cards */
.top-stat-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
    margin-bottom: 1.5rem;
}

.showcase-stat-card {
    background: linear-gradient(180deg, rgba(23, 31, 51, 0.75) 0%, rgba(15, 23, 42, 0.85) 100%);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    padding: 1.15rem 1.35rem;
    position: relative;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
    transition: transform 0.2s ease, border-color 0.2s ease;
}

.showcase-stat-card:hover {
    border-color: rgba(99, 102, 241, 0.4);
    transform: translateY(-2px);
}

.stat-header-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    color: #94a3b8;
    font-size: 0.85rem;
    font-weight: 600;
    margin-bottom: 0.35rem;
}

.stat-icon {
    font-size: 1.1rem;
}

.stat-big-num {
    font-size: 2.15rem;
    font-weight: 800;
    color: #ffffff;
    line-height: 1.1;
    letter-spacing: -0.02em;
}

/* Left Column: Exam Countdown Cards */
.countdown-glow-card {
    background: rgba(23, 31, 51, 0.8);
    border: 1px solid rgba(245, 158, 11, 0.3);
    border-radius: 12px;
    padding: 0.85rem 1.1rem;
    margin-bottom: 0.85rem;
    display: flex;
    align-items: center;
    gap: 0.6rem;
    box-shadow: 0 4px 15px rgba(245, 158, 11, 0.08);
}

.countdown-glow-card.critical {
    border-color: rgba(239, 68, 68, 0.4);
    box-shadow: 0 4px 15px rgba(239, 68, 68, 0.12);
}

.countdown-fire {
    font-size: 1.25rem;
}

.countdown-text-bold {
    font-weight: 700;
    font-size: 0.95rem;
    color: #fef08a;
}

.countdown-text-bold.critical {
    color: #fca5a5;
}

.countdown-sub {
    font-size: 0.75rem;
    color: #94a3b8;
}

/* Center Column: Weekly Timetable Grid */
.timetable-container {
    background: rgba(17, 24, 39, 0.8);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    padding: 1.25rem;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.3);
}

.timetable-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1.25rem;
    padding-bottom: 0.75rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.timetable-title {
    font-size: 1.25rem;
    font-weight: 800;
    color: #ffffff;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

.timetable-controls {
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

.today-pill {
    background: rgba(30, 41, 59, 0.8);
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #e2e8f0;
    padding: 0.25rem 0.75rem;
    border-radius: 6px;
    font-size: 0.8rem;
    font-weight: 600;
}

/* Grid Days Header */
.days-header-row {
    display: grid;
    grid-template-columns: 42px repeat(7, minmax(0, 1fr));
    gap: 4px;
    margin-bottom: 0.65rem;
    text-align: center;
    width: 100%;
}

.day-header-cell {
    font-size: 0.72rem;
    font-weight: 700;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    padding: 0.3rem 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

/* Grid Body */
.calendar-grid-body {
    display: grid;
    grid-template-columns: 42px repeat(7, minmax(0, 1fr));
    gap: 4px;
    position: relative;
    width: 100%;
}

.time-axis-col {
    display: flex;
    flex-direction: column;
    gap: 22px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    color: #64748b;
    padding-top: 4px;
}

.day-grid-col {
    background: rgba(15, 23, 42, 0.4);
    border: 1px dashed rgba(255, 255, 255, 0.05);
    border-radius: 8px;
    min-height: 380px;
    padding: 4px;
    display: flex;
    flex-direction: column;
    gap: 6px;
    min-width: 0;
    overflow: hidden;
}

/* Session Chips inside Calendar Grid */
.grid-session-chip {
    background: rgba(30, 41, 59, 0.85);
    border-left: 3px solid #6366f1;
    border-radius: 6px;
    padding: 0.35rem 0.45rem;
    font-size: 0.72rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
    border-top: 1px solid rgba(255, 255, 255, 0.05);
    border-right: 1px solid rgba(255, 255, 255, 0.05);
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    transition: all 0.15s ease;
    min-width: 0;
    overflow: hidden;
}

.grid-session-chip:hover {
    background: rgba(40, 53, 76, 0.95);
    transform: translateY(-1px);
}

.grid-session-chip.revision {
    border-left-color: #a855f7;
    background: rgba(39, 29, 63, 0.85);
}

.grid-session-chip.dsa {
    border-left-color: #0284c7;
}

.chip-time {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.62rem;
    font-weight: 600;
    color: #93c5fd;
    margin-bottom: 0.1rem;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.chip-subject {
    font-weight: 700;
    color: #ffffff;
    font-size: 0.7rem;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.chip-topic {
    font-size: 0.64rem;
    color: #cbd5e1;
    margin: 0.1rem 0 0.25rem 0;
    line-height: 1.15;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.chip-badge {
    display: inline-block;
    padding: 0.1rem 0.3rem;
    border-radius: 4px;
    font-size: 0.58rem;
    font-weight: 600;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.chip-badge-tag {
    background: rgba(99, 102, 241, 0.2);
    color: #c7d2fe;
    border: 1px solid rgba(99, 102, 241, 0.3);
}

.chip-badge-rev {
    background: rgba(168, 85, 247, 0.2);
    color: #e9d5ff;
    border: 1px solid rgba(168, 85, 247, 0.3);
}

/* Right Column: AI Strategic Recommendations */
.ai-panel-card {
    background: linear-gradient(180deg, rgba(23, 27, 48, 0.85) 0%, rgba(15, 20, 36, 0.95) 100%);
    border: 1px solid rgba(129, 140, 248, 0.25);
    border-radius: 16px;
    padding: 1.25rem;
    box-shadow: 0 8px 30px rgba(79, 70, 229, 0.1);
}

.ai-header-title {
    font-size: 1.15rem;
    font-weight: 800;
    color: #ffffff;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.2rem;
}

.ai-powered-by {
    font-size: 0.75rem;
    color: #818cf8;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 0.75rem;
}

.ai-sub-desc {
    font-size: 0.8rem;
    color: #94a3b8;
    line-height: 1.4;
    margin-bottom: 1rem;
    padding-bottom: 0.75rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.ai-strategy-item {
    background: rgba(30, 41, 59, 0.5);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 10px;
    padding: 0.85rem;
    margin-bottom: 0.75rem;
}

.ai-strategy-item h5 {
    margin: 0 0 0.35rem 0;
    font-size: 0.85rem;
    font-weight: 700;
    color: #e0e7ff;
}

.ai-strategy-item p {
    margin: 0;
    font-size: 0.75rem;
    color: #cbd5e1;
    line-height: 1.35;
}

.ai-strategy-item ul {
    margin: 0.35rem 0 0 0;
    padding-left: 1.1rem;
    font-size: 0.75rem;
    color: #cbd5e1;
}

.ai-strategy-item li {
    margin-bottom: 0.25rem;
}

/* Polish Streamlit elements */
div[data-testid="stSidebarNav"] {
    display: none;
}

section[data-testid="stSidebar"] {
    background-color: #0b0f19;
    border-right: 1px solid rgba(255, 255, 255, 0.06);
}
</style>
"""

def apply_custom_css():
    """Applies custom CSS to Streamlit app."""
    import streamlit as st
    st.html(CUSTOM_CSS)

