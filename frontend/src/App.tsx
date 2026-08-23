import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './hooks/useAuth';

import ProfessorLayout from './layouts/ProfessorLayout';
import StudentLayout from './layouts/StudentLayout';

import Login from './pages/professor/Login';
import Dashboard from './pages/professor/Dashboard';
import CreateAssignment from './pages/professor/CreateAssignment';
import AssignmentDetail from './pages/professor/AssignmentDetail';

import AssignmentPage from './pages/student/AssignmentPage';
import ResultsPage from './pages/student/ResultsPage';

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Navigate to="/professor/login" replace />} />
          
          <Route path="/professor/login" element={<Login />} />
          
          <Route element={<ProfessorLayout />}>
            <Route path="/professor/dashboard" element={<Dashboard />} />
            <Route path="/professor/assignments/new" element={<CreateAssignment />} />
            <Route path="/professor/assignments/:id" element={<AssignmentDetail />} />
          </Route>

          <Route element={<StudentLayout />}>
            <Route path="/a/:token" element={<AssignmentPage />} />
            <Route path="/a/:token/results" element={<ResultsPage />} />
            <Route path="/assignment/:token" element={<AssignmentPage />} />
            <Route path="/assignment/:token/results" element={<ResultsPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
