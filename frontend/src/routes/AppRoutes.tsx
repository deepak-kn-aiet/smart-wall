import React from 'react';
import { Routes, Route } from 'react-router-dom';
import {
  History,
  Settings,
} from 'lucide-react';
import {
  HomePage,
  LoginPage,
  RegisterPage,
  DashboardPage,
  CustomersPage,
  CreateCustomerPage,
  EditCustomerPage,
  BuildingsPage,
  CreateBuildingPage,
  EditBuildingPage,
  RoomsPage,
  CreateRoomPage,
  EditRoomPage,
  EstimatesPage,
  CreateEstimatePage,
  EstimateDetailsPage,
  QuotationsPage,
  CreateQuotationPage,
  QuotationDetailsPage,
  ProjectsPage,
  ProjectDetailsPage,
  PlaceholderPage,
} from '../pages';
import { ProtectedRoute } from './ProtectedRoute';
import { PublicOnlyRoute } from './PublicOnlyRoute';
import { AppLayout } from '../layouts/AppLayout';

export const AppRoutes: React.FC = () => {
  return (
    <Routes>
      {/* Public Routes */}
      <Route path="/" element={<HomePage />} />
      <Route
        path="/login"
        element={
          <PublicOnlyRoute>
            <LoginPage />
          </PublicOnlyRoute>
        }
      />
      <Route
        path="/register"
        element={
          <PublicOnlyRoute>
            <RegisterPage />
          </PublicOnlyRoute>
        }
      />

      {/* Authenticated Protected Routes in AppLayout */}
      <Route
        element={
          <ProtectedRoute>
            <AppLayout />
          </ProtectedRoute>
        }
      >
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/customers" element={<CustomersPage />} />
        <Route path="/customers/new" element={<CreateCustomerPage />} />
        <Route path="/customers/:customer_id/edit" element={<EditCustomerPage />} />
        <Route path="/buildings" element={<BuildingsPage />} />
        <Route path="/buildings/new" element={<CreateBuildingPage />} />
        <Route path="/buildings/:building_id/edit" element={<EditBuildingPage />} />
        <Route path="/buildings/:building_id/rooms" element={<RoomsPage />} />
        <Route path="/buildings/:building_id/rooms/new" element={<CreateRoomPage />} />
        <Route path="/buildings/:building_id/rooms/:room_id/edit" element={<EditRoomPage />} />
        <Route path="/estimates" element={<EstimatesPage />} />
        <Route path="/estimates/new" element={<CreateEstimatePage />} />
        <Route path="/estimates/:estimate_id" element={<EstimateDetailsPage />} />
        <Route path="/quotations" element={<QuotationsPage />} />
        <Route path="/quotations/new" element={<CreateQuotationPage />} />
        <Route path="/quotations/:quotation_id" element={<QuotationDetailsPage />} />
        <Route path="/projects" element={<ProjectsPage />} />
        <Route path="/projects/:project_id" element={<ProjectDetailsPage />} />
        <Route
          path="/history"
          element={<PlaceholderPage title="History" icon={History} />}
        />
        <Route
          path="/settings"
          element={<PlaceholderPage title="Settings" icon={Settings} />}
        />
      </Route>
    </Routes>
  );
};
