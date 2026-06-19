import { Sidebar } from './components/Sidebar';
import { Header } from './components/Header';
import { MessageList } from './components/MessageList';
import { InputArea } from './components/InputArea';
import { useChat } from './hooks/useChat';
import { useHistory } from './hooks/useHistory';
import { useSources } from './hooks/useSources';
import type { ChatHistoryItem, HistorySummary } from './types';

export default function App() {
  const { messages, isLoading, sendMessage, clearChat, loadFromHistory: loadChatHistory } = useChat();
  const { status, loading: sourcesLoading, refresh } = useSources();
  const { items: historyItems, loading: historyLoading, deleteItem: deleteHistory, getItem: getHistoryItem } = useHistory();

  const handleLoadHistory = async (summary: HistorySummary) => {
    const item = await getHistoryItem<ChatHistoryItem>(summary.id);
    if (!item) return;
    loadChatHistory(item);
  };

  return (
    <div className="flex h-full">
      <Sidebar
        status={status}
        loading={sourcesLoading}
        onRefresh={refresh}
        onNew={clearChat}
        history={historyItems}
        historyLoading={historyLoading}
        onLoadHistory={handleLoadHistory}
        onDeleteHistory={deleteHistory}
      />
      <div className="flex flex-1 flex-col overflow-hidden">
        <Header onClear={clearChat} hasMessages={messages.length > 0} />
        <MessageList messages={messages} />
        <InputArea onSend={sendMessage} isLoading={isLoading} />
      </div>
    </div>
  );
}
