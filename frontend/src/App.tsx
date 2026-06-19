import { useState } from 'react';
import { Sidebar } from './components/Sidebar';
import { Header } from './components/Header';
import { MessageList } from './components/MessageList';
import { InputArea } from './components/InputArea';
import { ResearchPage } from './components/research/ResearchPage';
import { SlidesPage } from './components/slides/SlidesPage';
import { useChat } from './hooks/useChat';
import { useHistory } from './hooks/useHistory';
import { useSources } from './hooks/useSources';
import type { ChatHistoryItem, HistorySummary, ResearchHistoryItem, SlidesHistoryItem } from './types';

export type AppTab = 'chat' | 'research' | 'slides';

export default function App() {
  const [activeTab, setActiveTab] = useState<AppTab>('chat');
  const [pendingSlideSource, setPendingSlideSource] = useState<{ topic: string; markdown: string; researchId?: string } | null>(null);
  const [pendingResearchLoad, setPendingResearchLoad] = useState<ResearchHistoryItem | null>(null);
  const [pendingSlidesLoad, setPendingSlidesLoad] = useState<SlidesHistoryItem | null>(null);
  const [researchKey, setResearchKey] = useState(0);
  const [slidesKey, setSlidesKey] = useState(0);
  const { messages, isLoading, sendMessage, clearChat, loadFromHistory: loadChatHistory } = useChat();
  const { status, loading: sourcesLoading, refresh } = useSources();
  const { items: historyItems, loading: historyLoading, fetchHistory, deleteItem: deleteHistory, getItem: getHistoryItem } = useHistory();

  const handleBuildSlides = async (topic: string, markdown: string, researchId?: string) => {
    // Check if a slide deck already exists for this paper
    if (researchId) {
      try {
        const params = new URLSearchParams({ topic });
        const res = await fetch(`/api/history/slides/by-paper/${encodeURIComponent(researchId)}?${params}`);
        if (res.ok) {
          const item = await res.json();
          setPendingSlidesLoad(item as SlidesHistoryItem);
          setPendingSlideSource(null);
          setSlidesKey((k) => k + 1);
          setActiveTab('slides');
          return;
        }
      } catch {
        // Fall through to fresh plan
      }
    }
    setPendingSlideSource({ topic, markdown, researchId });
    setPendingSlidesLoad(null);
    setSlidesKey((k) => k + 1);
    setActiveTab('slides');
  };

  const handleTabChange = (tab: AppTab) => {
    if (tab === 'chat') {
      clearChat();
    } else if (tab === 'research') {
      setPendingResearchLoad(null);
      setResearchKey((k) => k + 1);
    } else if (tab === 'slides') {
      setPendingSlidesLoad(null);
      setPendingSlideSource(null);
      setSlidesKey((k) => k + 1);
    }
    setActiveTab(tab);
    fetchHistory(tab);
  };

  const handleNew = (tab: AppTab) => {
    if (tab === 'chat') {
      clearChat();
    } else if (tab === 'research') {
      setPendingResearchLoad(null);
      setResearchKey((k) => k + 1);
    } else if (tab === 'slides') {
      setPendingSlidesLoad(null);
      setPendingSlideSource(null);
      setSlidesKey((k) => k + 1);
    }
    setActiveTab(tab);
  };

  const handleLoadHistory = async (summary: HistorySummary) => {
    const item = await getHistoryItem<ChatHistoryItem | ResearchHistoryItem | SlidesHistoryItem>(summary.id);
    if (!item) return;
    if (item.type === 'chat') {
      loadChatHistory(item as ChatHistoryItem);
      setActiveTab('chat');
    } else if (item.type === 'research') {
      setResearchKey((k) => k + 1);
      setPendingResearchLoad(item as ResearchHistoryItem);
      setActiveTab('research');
    } else if (item.type === 'slides') {
      setSlidesKey((k) => k + 1);
      setPendingSlidesLoad(item as SlidesHistoryItem);
      setActiveTab('slides');
    }
  };

  return (
    <div className="flex h-full">
      <Sidebar
        status={status}
        loading={sourcesLoading}
        onRefresh={refresh}
        activeTab={activeTab}
        onTabChange={handleTabChange}
        onNew={handleNew}
        history={historyItems}
        historyLoading={historyLoading}
        onLoadHistory={handleLoadHistory}
        onDeleteHistory={deleteHistory}
      />
      <div className="flex flex-1 flex-col overflow-hidden">
        {activeTab === 'chat' && (
          <>
            <Header onClear={clearChat} hasMessages={messages.length > 0} />
            <MessageList messages={messages} />
            <InputArea onSend={sendMessage} isLoading={isLoading} />
          </>
        )}
        {activeTab === 'research' && (
          <ResearchPage
            key={researchKey}
            onBuildSlides={handleBuildSlides}
            loadItem={pendingResearchLoad}
          />
        )}
        {activeTab === 'slides' && (
          <SlidesPage
            key={slidesKey}
            sourceContent={pendingSlideSource}
            onMounted={() => setPendingSlideSource(null)}
            loadItem={pendingSlidesLoad}
          />
        )}
      </div>
    </div>
  );
}
