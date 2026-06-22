import { Navigate, Route, Routes, useLocation } from "react-router-dom";
import Layout from "./components/Layout.jsx";
import { TargetProvider } from "./components/TargetContext.jsx";
import Landing from "./pages/Landing.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import RepoMap from "./pages/RepoMap.jsx";
import LearningPath from "./pages/LearningPath.jsx";
import Chat from "./pages/Chat.jsx";
import Settings from "./pages/Settings.jsx";

export default function App() {
  const location = useLocation();
  const isLanding = location.pathname === "/";

  return (
    <TargetProvider>
      {isLanding ? (
        <Routes>
          <Route path="/" element={<Landing />} />
        </Routes>
      ) : (
        <Layout>
          <Routes>
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/map" element={<RepoMap />} />
            <Route path="/learning" element={<LearningPath />} />
            <Route path="/chat" element={<Chat />} />
            <Route path="/settings" element={<Settings />} />
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </Layout>
      )}
    </TargetProvider>
  );
}
