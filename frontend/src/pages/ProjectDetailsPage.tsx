import React, { useState, useEffect, useCallback } from 'react';
import { useParams, Link } from 'react-router-dom';
import axios from 'axios';
import {
  ArrowLeft,
  FolderKanban,
  AlertCircle,
  RefreshCw,
  Clock,
  Building2,
  User as UserIcon,
  FileText,
  Calendar,
  Key,
  Layers,
  CheckCircle2,
  Play,
  Check,
  Circle,
  Activity,
  Boxes,
  Plus,
  Pencil,
  Trash2,
  X,
  Users,
  HardHat,
  Receipt,
  UserCheck,
  Phone,
} from 'lucide-react';
import { projectService } from '../services/projectService';
import { customerService } from '../services/customerService';
import { buildingService } from '../services/buildingService';
import { quotationService } from '../services/quotationService';
import { constructionStageService } from '../services/constructionStageService';
import { projectProgressService } from '../services/projectProgressService';
import { projectMaterialService } from '../services/projectMaterialService';
import { materialService } from '../services/materialService';
import { projectLabourService } from '../services/projectLabourService';
import { labourService } from '../services/labourService';
import { projectExpenseService } from '../services/projectExpenseService';
import { projectWorkerService } from '../services/projectWorkerService';
import type { Project } from '../types/project';
import type {
  ConstructionStage,
  ConstructionStageStatus,
  ConstructionStageType,
} from '../types/constructionStage';
import type { ProjectProgressSummary } from '../types/projectProgress';
import type { ProjectMaterial } from '../types/projectMaterial';
import type { Material } from '../types/material';
import type { ProjectLabour } from '../types/projectLabour';
import type { LabourRole, LabourWorkType, LabourRate } from '../types/labour';
import type { ProjectExpense } from '../types/projectExpense';
import type { ProjectWorker } from '../types/projectWorker';

const STAGE_NAME_MAP: Record<ConstructionStageType, string> = {
  PLANNING: 'Planning',
  SITE_PREPARATION: 'Site Preparation',
  SURFACE_PRIMING: 'Surface Priming',
  FIRST_COAT: 'First Coat',
  SECOND_COAT: 'Second Coat',
  INSPECTION: 'Inspection',
  COMPLETED: 'Completed',
};

export const ProjectDetailsPage: React.FC = () => {
  const { project_id } = useParams<{ project_id: string }>();

  const [project, setProject] = useState<Project | null>(null);
  const [customerName, setCustomerName] = useState<string | null>(null);
  const [buildingName, setBuildingName] = useState<string | null>(null);
  const [quotationNumber, setQuotationNumber] = useState<string | null>(null);

  // Stage state
  const [stages, setStages] = useState<ConstructionStage[]>([]);
  const [isStagesLoading, setIsStagesLoading] = useState<boolean>(true);
  const [stageError, setStageError] = useState<string | null>(null);
  const [stageActionError, setStageActionError] = useState<string | null>(null);
  const [executingStageId, setExecutingStageId] = useState<string | null>(null);

  // Progress summary state
  const [progress, setProgress] = useState<ProjectProgressSummary | null>(null);
  const [isProgressLoading, setIsProgressLoading] = useState<boolean>(true);
  const [progressError, setProgressError] = useState<string | null>(null);

  // Project Materials state
  const [projectMaterials, setProjectMaterials] = useState<ProjectMaterial[]>([]);
  const [isPMsLoading, setIsPMsLoading] = useState<boolean>(true);
  const [pmError, setPmError] = useState<string | null>(null);
  const [pmActionError, setPmActionError] = useState<string | null>(null);
  const [catalogMaterials, setCatalogMaterials] = useState<Material[]>([]);

  // PM Modals state
  const [isAddPMModalOpen, setIsAddPMModalOpen] = useState<boolean>(false);
  const [isEditPMModalOpen, setIsEditPMModalOpen] = useState<boolean>(false);
  const [isDeletePMModalOpen, setIsDeletePMModalOpen] = useState<boolean>(false);
  const [selectedPM, setSelectedPM] = useState<ProjectMaterial | null>(null);

  // PM Form fields
  const [formMaterialId, setFormMaterialId] = useState<string>('');
  const [formDelivered, setFormDelivered] = useState<string>('0');
  const [formConsumed, setFormConsumed] = useState<string>('0');
  const [isPMSubmitting, setIsPMSubmitting] = useState<boolean>(false);

  // Project Labour state
  const [projectLabour, setProjectLabour] = useState<ProjectLabour[]>([]);
  const [isPLsLoading, setIsPLsLoading] = useState<boolean>(true);
  const [plError, setPlError] = useState<string | null>(null);
  const [plActionError, setPlActionError] = useState<string | null>(null);

  // Labour Catalog options
  const [labourRoles, setLabourRoles] = useState<LabourRole[]>([]);
  const [labourWorkTypes, setLabourWorkTypes] = useState<LabourWorkType[]>([]);
  const [labourRates, setLabourRates] = useState<LabourRate[]>([]);

  // PL Modals state
  const [isAddPLModalOpen, setIsAddPLModalOpen] = useState<boolean>(false);
  const [isEditPLModalOpen, setIsEditPLModalOpen] = useState<boolean>(false);
  const [isDeletePLModalOpen, setIsDeletePLModalOpen] = useState<boolean>(false);
  const [selectedPL, setSelectedPL] = useState<ProjectLabour | null>(null);

  // PL Form fields
  const [formRoleId, setFormRoleId] = useState<string>('');
  const [formWorkTypeId, setFormWorkTypeId] = useState<string>('');
  const [formRateId, setFormRateId] = useState<string>('');
  const [formPlannedQuantity, setFormPlannedQuantity] = useState<string>('1');
  const [isPLSubmitting, setIsPLSubmitting] = useState<boolean>(false);

  // Project Expenses state
  const [projectExpenses, setProjectExpenses] = useState<ProjectExpense[]>([]);
  const [isExpsLoading, setIsExpsLoading] = useState<boolean>(true);
  const [expError, setExpError] = useState<string | null>(null);
  const [expActionError, setExpActionError] = useState<string | null>(null);

  // Expense Modals state
  const [isAddExpModalOpen, setIsAddExpModalOpen] = useState<boolean>(false);
  const [isEditExpModalOpen, setIsEditExpModalOpen] = useState<boolean>(false);
  const [isDeleteExpModalOpen, setIsDeleteExpModalOpen] = useState<boolean>(false);
  const [selectedExp, setSelectedExp] = useState<ProjectExpense | null>(null);

  // Expense Form fields
  const [formExpCategory, setFormExpCategory] = useState<string>('');
  const [formExpDescription, setFormExpDescription] = useState<string>('');
  const [formExpAmount, setFormExpAmount] = useState<string>('');
  const [formExpDate, setFormExpDate] = useState<string>('');
  const [isExpSubmitting, setIsExpSubmitting] = useState<boolean>(false);

  // Project Workers state
  const [projectWorkers, setProjectWorkers] = useState<ProjectWorker[]>([]);
  const [isWorkersLoading, setIsWorkersLoading] = useState<boolean>(true);
  const [workerError, setWorkerError] = useState<string | null>(null);
  const [workerActionError, setWorkerActionError] = useState<string | null>(null);

  // Worker Modals state
  const [isAddWorkerModalOpen, setIsAddWorkerModalOpen] = useState<boolean>(false);
  const [isEditWorkerModalOpen, setIsEditWorkerModalOpen] = useState<boolean>(false);
  const [isDeleteWorkerModalOpen, setIsDeleteWorkerModalOpen] = useState<boolean>(false);
  const [selectedWorker, setSelectedWorker] = useState<ProjectWorker | null>(null);

  // Worker Form fields
  const [formWorkerName, setFormWorkerName] = useState<string>('');
  const [formWorkerPhone, setFormWorkerPhone] = useState<string>('');
  const [formWorkerRoleId, setFormWorkerRoleId] = useState<string>('');
  const [isWorkerSubmitting, setIsWorkerSubmitting] = useState<boolean>(false);

  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Fetch stages helper
  const fetchStages = useCallback(async (projId: string) => {
    setIsStagesLoading(true);
    setStageError(null);
    try {
      const res = await constructionStageService.getProjectStages(projId);
      setStages(res.items);
    } catch (err) {
      if (axios.isAxiosError(err)) {
        if (err.response?.status === 404) {
          setStageError('Construction stages not found or access denied.');
        } else if (err.response?.status === 401) {
          // Handled by global auth interceptor
        } else {
          setStageError('Failed to load construction stages.');
        }
      } else {
        setStageError('An unexpected error occurred while fetching construction stages.');
      }
    } finally {
      setIsStagesLoading(false);
    }
  }, []);

  // Fetch progress summary helper
  const fetchProgress = useCallback(async (projId: string) => {
    setIsProgressLoading(true);
    setProgressError(null);
    try {
      const res = await projectProgressService.getProjectProgress(projId);
      setProgress(res);
    } catch (err) {
      if (axios.isAxiosError(err)) {
        if (err.response?.status === 404) {
          setProgressError('Project progress summary not found or access denied.');
        } else if (err.response?.status === 401) {
          // Handled by global auth interceptor
        } else {
          setProgressError('Failed to load project progress summary.');
        }
      } else {
        setProgressError('An unexpected error occurred while fetching progress summary.');
      }
    } finally {
      setIsProgressLoading(false);
    }
  }, []);

  // Fetch project materials helper
  const fetchProjectMaterials = useCallback(async (projId: string) => {
    setIsPMsLoading(true);
    setPmError(null);
    try {
      const res = await projectMaterialService.getProjectMaterials(projId);
      setProjectMaterials(res.items);
    } catch (err) {
      if (axios.isAxiosError(err)) {
        if (err.response?.status === 404) {
          setPmError('Project materials record not found or access denied.');
        } else if (err.response?.status === 401) {
          // Handled by global auth interceptor
        } else {
          setPmError('Failed to load project materials tracking records.');
        }
      } else {
        setPmError('An unexpected error occurred while fetching project materials.');
      }
    } finally {
      setIsPMsLoading(false);
    }
  }, []);

  // Fetch project labour helper
  const fetchProjectLabour = useCallback(async (projId: string) => {
    setIsPLsLoading(true);
    setPlError(null);
    try {
      const res = await projectLabourService.getProjectLabour(projId);
      setProjectLabour(res.items);
    } catch (err) {
      if (axios.isAxiosError(err)) {
        if (err.response?.status === 404) {
          setPlError('Project labour records not found or access denied.');
        } else if (err.response?.status === 401) {
          // Handled by global auth interceptor
        } else {
          setPlError('Failed to load project labour requirement records.');
        }
      } else {
        setPlError('An unexpected error occurred while fetching project labour.');
      }
    } finally {
      setIsPLsLoading(false);
    }
  }, []);

  // Fetch project expenses helper
  const fetchProjectExpenses = useCallback(async (projId: string) => {
    setIsExpsLoading(true);
    setExpError(null);
    try {
      const res = await projectExpenseService.getProjectExpenses(projId);
      setProjectExpenses(res.items);
    } catch (err) {
      if (axios.isAxiosError(err)) {
        if (err.response?.status === 404) {
          setExpError('Project expense records not found or access denied.');
        } else if (err.response?.status === 401) {
          // Handled by global auth interceptor
        } else {
          setExpError('Failed to load project expense records.');
        }
      } else {
        setExpError('An unexpected error occurred while fetching project expenses.');
      }
    } finally {
      setIsExpsLoading(false);
    }
  }, []);

  // Fetch project workers helper
  const fetchProjectWorkers = useCallback(async (projId: string) => {
    setIsWorkersLoading(true);
    setWorkerError(null);
    try {
      const res = await projectWorkerService.getProjectWorkers(projId);
      setProjectWorkers(res.items);
    } catch (err) {
      if (axios.isAxiosError(err)) {
        if (err.response?.status === 404) {
          setWorkerError('Project worker records not found or access denied.');
        } else if (err.response?.status === 401) {
          // Handled by global auth interceptor
        } else {
          setWorkerError('Failed to load project worker records.');
        }
      } else {
        setWorkerError('An unexpected error occurred while fetching project workers.');
      }
    } finally {
      setIsWorkersLoading(false);
    }
  }, []);

  // Fetch catalog options
  const fetchCatalogs = useCallback(async () => {
    try {
      const [matRes, rolesRes, wtRes, ratesRes] = await Promise.all([
        materialService.getMaterials({ limit: 100 }).catch(() => null),
        labourService.getLabourRoles({ limit: 100 }).catch(() => null),
        labourService.getLabourWorkTypes({ limit: 100 }).catch(() => null),
        labourService.getLabourRates({ limit: 100 }).catch(() => null),
      ]);
      if (matRes) setCatalogMaterials(matRes.items);
      if (rolesRes) setLabourRoles(rolesRes.items);
      if (wtRes) setLabourWorkTypes(wtRes.items);
      if (ratesRes) setLabourRates(ratesRes.items);
    } catch {
      // Fallback
    }
  }, []);

  // Fetch project, stages, progress, materials, labour, expenses, & workers
  const fetchProject = useCallback(async () => {
    if (!project_id) return;
    setIsLoading(true);
    setError(null);

    try {
      const data = await projectService.getProject(project_id);
      setProject(data);

      // Fetch stages, progress, materials, labour, expenses, workers & catalogs concurrently
      await Promise.all([
        fetchStages(project_id),
        fetchProgress(project_id),
        fetchProjectMaterials(project_id),
        fetchProjectLabour(project_id),
        fetchProjectExpenses(project_id),
        fetchProjectWorkers(project_id),
        fetchCatalogs(),
      ]);

      // Attempt loading relationship names for display enhancement
      try {
        const [cust, build, quot] = await Promise.all([
          customerService.getCustomer(data.customer_id).catch(() => null),
          buildingService.getBuilding(data.building_id).catch(() => null),
          quotationService.getQuotation(data.quotation_id).catch(() => null),
        ]);
        if (cust) setCustomerName(cust.name);
        if (build) setBuildingName(build.name);
        if (quot) setQuotationNumber(quot.quotation_number);
      } catch {
        // Fallbacks to raw UUIDs apply automatically
      }
    } catch (err) {
      if (axios.isAxiosError(err)) {
        if (err.response?.status === 404) {
          setError('Project not found or access denied.');
        } else if (err.response?.status === 401) {
          // Handled by global auth interceptor
        } else {
          setError('Failed to fetch project details. Please check your connection and try again.');
        }
      } else {
        setError('An unexpected error occurred while loading project details.');
      }
    } finally {
      setIsLoading(false);
    }
  }, [
    project_id,
    fetchStages,
    fetchProgress,
    fetchProjectMaterials,
    fetchProjectLabour,
    fetchProjectExpenses,
    fetchProjectWorkers,
    fetchCatalogs,
  ]);

  useEffect(() => {
    fetchProject();
  }, [fetchProject]);

  // Stage transition action handlers
  const handleStartStage = async (stageId: string) => {
    if (executingStageId || !project_id) return;
    setExecutingStageId(stageId);
    setStageActionError(null);

    try {
      await constructionStageService.startConstructionStage(stageId);
      await Promise.all([
        fetchStages(project_id),
        fetchProgress(project_id),
      ]);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.data?.detail) {
        setStageActionError(err.response.data.detail);
      } else {
        setStageActionError('Failed to start construction stage. Please try again.');
      }
    } finally {
      setExecutingStageId(null);
    }
  };

  const handleCompleteStage = async (stageId: string) => {
    if (executingStageId || !project_id) return;
    setExecutingStageId(stageId);
    setStageActionError(null);

    try {
      await constructionStageService.completeConstructionStage(stageId);
      await Promise.all([
        fetchStages(project_id),
        fetchProgress(project_id),
      ]);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.data?.detail) {
        setStageActionError(err.response.data.detail);
      } else {
        setStageActionError('Failed to complete construction stage. Please try again.');
      }
    } finally {
      setExecutingStageId(null);
    }
  };

  // Project Material Handlers
  const handleOpenAddPMModal = () => {
    setFormMaterialId('');
    setFormDelivered('0');
    setFormConsumed('0');
    setPmActionError(null);
    setIsAddPMModalOpen(true);
  };

  const handleAddPMSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!project_id || isPMSubmitting) return;

    const delivered = parseFloat(formDelivered) || 0;
    const consumed = parseFloat(formConsumed) || 0;

    if (!formMaterialId) {
      setPmActionError('Please select a material from the catalog.');
      return;
    }
    if (consumed > delivered) {
      setPmActionError('Consumed quantity cannot exceed delivered quantity.');
      return;
    }

    setIsPMSubmitting(true);
    setPmActionError(null);

    try {
      await projectMaterialService.createProjectMaterial(project_id, {
        material_id: formMaterialId,
        delivered_quantity: delivered,
        consumed_quantity: consumed,
      });
      setIsAddPMModalOpen(false);
      await fetchProjectMaterials(project_id);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.data?.detail) {
        setPmActionError(err.response.data.detail);
      } else {
        setPmActionError('Failed to record site material quantities.');
      }
    } finally {
      setIsPMSubmitting(false);
    }
  };

  const handleOpenEditPMModal = (pm: ProjectMaterial) => {
    setSelectedPM(pm);
    setFormDelivered(String(pm.delivered_quantity));
    setFormConsumed(String(pm.consumed_quantity));
    setPmActionError(null);
    setIsEditPMModalOpen(true);
  };

  const handleEditPMSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!project_id || !selectedPM || isPMSubmitting) return;

    const delivered = parseFloat(formDelivered) || 0;
    const consumed = parseFloat(formConsumed) || 0;

    if (consumed > delivered) {
      setPmActionError('Consumed quantity cannot exceed delivered quantity.');
      return;
    }

    setIsPMSubmitting(true);
    setPmActionError(null);

    try {
      await projectMaterialService.updateProjectMaterial(project_id, selectedPM.id, {
        delivered_quantity: delivered,
        consumed_quantity: consumed,
      });
      setIsEditPMModalOpen(false);
      setSelectedPM(null);
      await fetchProjectMaterials(project_id);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.data?.detail) {
        setPmActionError(err.response.data.detail);
      } else {
        setPmActionError('Failed to update site material quantities.');
      }
    } finally {
      setIsPMSubmitting(false);
    }
  };

  const handleOpenDeletePMModal = (pm: ProjectMaterial) => {
    setSelectedPM(pm);
    setPmActionError(null);
    setIsDeletePMModalOpen(true);
  };

  const handleDeletePMConfirm = async () => {
    if (!project_id || !selectedPM || isPMSubmitting) return;

    setIsPMSubmitting(true);
    setPmActionError(null);

    try {
      await projectMaterialService.deleteProjectMaterial(project_id, selectedPM.id);
      setIsDeletePMModalOpen(false);
      setSelectedPM(null);
      await fetchProjectMaterials(project_id);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.data?.detail) {
        setPmActionError(err.response.data.detail);
      } else {
        setPmActionError('Failed to delete project material record.');
      }
    } finally {
      setIsPMSubmitting(false);
    }
  };

  // Project Labour Handlers
  const handleOpenAddPLModal = () => {
    setFormRoleId('');
    setFormWorkTypeId('');
    setFormRateId('');
    setFormPlannedQuantity('1');
    setPlActionError(null);
    setIsAddPLModalOpen(true);
  };

  const handleRoleOrWorkTypeChange = (roleId: string, workTypeId: string) => {
    setFormRoleId(roleId);
    setFormWorkTypeId(workTypeId);
    setFormRateId('');

    if (roleId && workTypeId) {
      const matchedRate = labourRates.find(
        (r) => r.labour_role_id === roleId && r.work_type_id === workTypeId
      );
      if (matchedRate) {
        setFormRateId(matchedRate.id);
      }
    }
  };

  const handleAddPLSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!project_id || isPLSubmitting) return;

    const qty = parseFloat(formPlannedQuantity) || 0;

    if (!formRoleId || !formWorkTypeId || !formRateId) {
      setPlActionError('Please select a valid Labour Role, Work Type, and Rate.');
      return;
    }
    if (qty <= 0) {
      setPlActionError('Planned quantity must be greater than 0.');
      return;
    }

    setIsPLSubmitting(true);
    setPlActionError(null);

    try {
      await projectLabourService.createProjectLabour(project_id, {
        labour_role_id: formRoleId,
        work_type_id: formWorkTypeId,
        labour_rate_id: formRateId,
        planned_quantity: qty,
      });
      setIsAddPLModalOpen(false);
      await fetchProjectLabour(project_id);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.data?.detail) {
        setPlActionError(err.response.data.detail);
      } else {
        setPlActionError('Failed to assign labour requirement.');
      }
    } finally {
      setIsPLSubmitting(false);
    }
  };

  const handleOpenEditPLModal = (pl: ProjectLabour) => {
    setSelectedPL(pl);
    setFormPlannedQuantity(String(pl.planned_quantity));
    setPlActionError(null);
    setIsEditPLModalOpen(true);
  };

  const handleEditPLSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!project_id || !selectedPL || isPLSubmitting) return;

    const qty = parseFloat(formPlannedQuantity) || 0;

    if (qty <= 0) {
      setPlActionError('Planned quantity must be greater than 0.');
      return;
    }

    setIsPLSubmitting(true);
    setPlActionError(null);

    try {
      await projectLabourService.updateProjectLabour(project_id, selectedPL.id, {
        planned_quantity: qty,
      });
      setIsEditPLModalOpen(false);
      setSelectedPL(null);
      await fetchProjectLabour(project_id);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.data?.detail) {
        setPlActionError(err.response.data.detail);
      } else {
        setPlActionError('Failed to update labour requirement.');
      }
    } finally {
      setIsPLSubmitting(false);
    }
  };

  const handleOpenDeletePLModal = (pl: ProjectLabour) => {
    setSelectedPL(pl);
    setPlActionError(null);
    setIsDeletePLModalOpen(true);
  };

  const handleDeletePLConfirm = async () => {
    if (!project_id || !selectedPL || isPLSubmitting) return;

    setIsPLSubmitting(true);
    setPlActionError(null);

    try {
      await projectLabourService.deleteProjectLabour(project_id, selectedPL.id);
      setIsDeletePLModalOpen(false);
      setSelectedPL(null);
      await fetchProjectLabour(project_id);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.data?.detail) {
        setPlActionError(err.response.data.detail);
      } else {
        setPlActionError('Failed to delete project labour record.');
      }
    } finally {
      setIsPLSubmitting(false);
    }
  };

  // Project Expense Handlers
  const handleOpenAddExpModal = () => {
    setFormExpCategory('');
    setFormExpDescription('');
    setFormExpAmount('');
    setFormExpDate(new Date().toISOString().split('T')[0]);
    setExpActionError(null);
    setIsAddExpModalOpen(true);
  };

  const handleAddExpSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!project_id || isExpSubmitting) return;

    const amt = parseFloat(formExpAmount) || 0;

    if (!formExpCategory.trim()) {
      setExpActionError('Category is required.');
      return;
    }
    if (!formExpDescription.trim()) {
      setExpActionError('Description is required.');
      return;
    }
    if (amt <= 0) {
      setExpActionError('Amount must be greater than 0.');
      return;
    }
    if (!formExpDate) {
      setExpActionError('Expense date is required.');
      return;
    }

    setIsExpSubmitting(true);
    setExpActionError(null);

    try {
      await projectExpenseService.createProjectExpense(project_id, {
        category: formExpCategory.trim(),
        description: formExpDescription.trim(),
        amount: amt,
        expense_date: formExpDate,
      });
      setIsAddExpModalOpen(false);
      await fetchProjectExpenses(project_id);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.data?.detail) {
        setExpActionError(err.response.data.detail);
      } else {
        setExpActionError('Failed to record project expense.');
      }
    } finally {
      setIsExpSubmitting(false);
    }
  };

  const handleOpenEditExpModal = (exp: ProjectExpense) => {
    setSelectedExp(exp);
    setFormExpCategory(exp.category);
    setFormExpDescription(exp.description);
    setFormExpAmount(String(exp.amount));
    setFormExpDate(exp.expense_date);
    setExpActionError(null);
    setIsEditExpModalOpen(true);
  };

  const handleEditExpSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!project_id || !selectedExp || isExpSubmitting) return;

    const amt = parseFloat(formExpAmount) || 0;

    if (!formExpCategory.trim()) {
      setExpActionError('Category is required.');
      return;
    }
    if (!formExpDescription.trim()) {
      setExpActionError('Description is required.');
      return;
    }
    if (amt <= 0) {
      setExpActionError('Amount must be greater than 0.');
      return;
    }
    if (!formExpDate) {
      setExpActionError('Expense date is required.');
      return;
    }

    setIsExpSubmitting(true);
    setExpActionError(null);

    try {
      await projectExpenseService.updateProjectExpense(project_id, selectedExp.id, {
        category: formExpCategory.trim(),
        description: formExpDescription.trim(),
        amount: amt,
        expense_date: formExpDate,
      });
      setIsEditExpModalOpen(false);
      setSelectedExp(null);
      await fetchProjectExpenses(project_id);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.data?.detail) {
        setExpActionError(err.response.data.detail);
      } else {
        setExpActionError('Failed to update project expense.');
      }
    } finally {
      setIsExpSubmitting(false);
    }
  };

  const handleOpenDeleteExpModal = (exp: ProjectExpense) => {
    setSelectedExp(exp);
    setExpActionError(null);
    setIsDeleteExpModalOpen(true);
  };

  const handleDeleteExpConfirm = async () => {
    if (!project_id || !selectedExp || isExpSubmitting) return;

    setIsExpSubmitting(true);
    setExpActionError(null);

    try {
      await projectExpenseService.deleteProjectExpense(project_id, selectedExp.id);
      setIsDeleteExpModalOpen(false);
      setSelectedExp(null);
      await fetchProjectExpenses(project_id);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.data?.detail) {
        setExpActionError(err.response.data.detail);
      } else {
        setExpActionError('Failed to delete project expense record.');
      }
    } finally {
      setIsExpSubmitting(false);
    }
  };

  // Project Worker Handlers
  const handleOpenAddWorkerModal = () => {
    setFormWorkerName('');
    setFormWorkerPhone('');
    setFormWorkerRoleId('');
    setWorkerActionError(null);
    setIsAddWorkerModalOpen(true);
  };

  const handleAddWorkerSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!project_id || isWorkerSubmitting) return;

    if (!formWorkerName.trim()) {
      setWorkerActionError('Worker name is required.');
      return;
    }
    if (!formWorkerPhone.trim()) {
      setWorkerActionError('Worker phone number is required.');
      return;
    }
    if (!formWorkerRoleId) {
      setWorkerActionError('Please select a labour role.');
      return;
    }

    setIsWorkerSubmitting(true);
    setWorkerActionError(null);

    try {
      await projectWorkerService.createProjectWorker(project_id, {
        name: formWorkerName.trim(),
        phone: formWorkerPhone.trim(),
        labour_role_id: formWorkerRoleId,
      });
      setIsAddWorkerModalOpen(false);
      await fetchProjectWorkers(project_id);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.data?.detail) {
        setWorkerActionError(err.response.data.detail);
      } else {
        setWorkerActionError('Failed to assign worker to project.');
      }
    } finally {
      setIsWorkerSubmitting(false);
    }
  };

  const handleOpenEditWorkerModal = (worker: ProjectWorker) => {
    setSelectedWorker(worker);
    setFormWorkerName(worker.name);
    setFormWorkerPhone(worker.phone);
    setFormWorkerRoleId(worker.labour_role_id);
    setWorkerActionError(null);
    setIsEditWorkerModalOpen(true);
  };

  const handleEditWorkerSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!project_id || !selectedWorker || isWorkerSubmitting) return;

    if (!formWorkerName.trim()) {
      setWorkerActionError('Worker name is required.');
      return;
    }
    if (!formWorkerPhone.trim()) {
      setWorkerActionError('Worker phone number is required.');
      return;
    }
    if (!formWorkerRoleId) {
      setWorkerActionError('Please select a labour role.');
      return;
    }

    setIsWorkerSubmitting(true);
    setWorkerActionError(null);

    try {
      await projectWorkerService.updateProjectWorker(project_id, selectedWorker.id, {
        name: formWorkerName.trim(),
        phone: formWorkerPhone.trim(),
        labour_role_id: formWorkerRoleId,
      });
      setIsEditWorkerModalOpen(false);
      setSelectedWorker(null);
      await fetchProjectWorkers(project_id);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.data?.detail) {
        setWorkerActionError(err.response.data.detail);
      } else {
        setWorkerActionError('Failed to update worker details.');
      }
    } finally {
      setIsWorkerSubmitting(false);
    }
  };

  const handleOpenDeleteWorkerModal = (worker: ProjectWorker) => {
    setSelectedWorker(worker);
    setWorkerActionError(null);
    setIsDeleteWorkerModalOpen(true);
  };

  const handleDeleteWorkerConfirm = async () => {
    if (!project_id || !selectedWorker || isWorkerSubmitting) return;

    setIsWorkerSubmitting(true);
    setWorkerActionError(null);

    try {
      await projectWorkerService.deleteProjectWorker(project_id, selectedWorker.id);
      setIsDeleteWorkerModalOpen(false);
      setSelectedWorker(null);
      await fetchProjectWorkers(project_id);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.data?.detail) {
        setWorkerActionError(err.response.data.detail);
      } else {
        setWorkerActionError('Failed to delete project worker record.');
      }
    } finally {
      setIsWorkerSubmitting(false);
    }
  };

  const getWorkerRoleName = (worker: ProjectWorker): string => {
    if (worker.role_name) return worker.role_name;
    const matched = labourRoles.find((r) => r.id === worker.labour_role_id);
    return matched ? matched.name : 'Site Worker';
  };

  const formatDate = (dateStr: string | undefined | null): string => {
    if (!dateStr) return 'N/A';
    try {
      return new Date(dateStr).toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      });
    } catch {
      return dateStr;
    }
  };

  const formatSimpleDate = (dateStr: string | undefined | null): string => {
    if (!dateStr) return 'N/A';
    try {
      return new Date(dateStr).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
      });
    } catch {
      return dateStr;
    }
  };

  const renderStatusBadge = (status: string) => {
    switch (status.toUpperCase()) {
      case 'PLANNING':
      default:
        return (
          <span className="inline-flex items-center space-x-1 px-3 py-1 rounded-full text-xs font-semibold bg-indigo-950/70 text-indigo-300 border border-indigo-800/80">
            <Clock className="w-3.5 h-3.5 text-indigo-400" />
            <span>Planning</span>
          </span>
        );
    }
  };

  const renderStageStatusBadge = (status: ConstructionStageStatus) => {
    switch (status) {
      case 'COMPLETED':
        return (
          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-950/70 text-emerald-300 border border-emerald-800/80">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
            <span>Completed</span>
          </span>
        );
      case 'IN_PROGRESS':
        return (
          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-950/70 text-amber-300 border border-amber-800/80 animate-pulse">
            <Clock className="w-3.5 h-3.5 text-amber-400" />
            <span>In Progress</span>
          </span>
        );
      case 'PENDING':
      default:
        return (
          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-slate-800/80 text-slate-400 border border-slate-700/80">
            <Circle className="w-3.5 h-3.5 text-slate-500" />
            <span>Pending</span>
          </span>
        );
    }
  };

  return (
    <div className="space-y-6 max-w-5xl mx-auto">
      {/* Top Navigation Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <Link
            to="/projects"
            className="inline-flex items-center space-x-2 text-sm font-medium text-slate-400 hover:text-indigo-400 transition-colors mb-2 cursor-pointer"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>Back to Projects</span>
          </Link>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight flex items-center gap-3">
            <FolderKanban className="w-7 h-7 text-indigo-400" />
            <span>{project?.name || 'Project Details'}</span>
          </h1>
        </div>

        {project && renderStatusBadge(project.status)}
      </div>

      {/* Main Error Alert */}
      {error && (
        <div className="p-4 rounded-xl bg-red-950/50 border border-red-800/80 text-red-200 text-sm flex items-center justify-between gap-4">
          <div className="flex items-center space-x-2.5">
            <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
            <span>{error}</span>
          </div>
          <button
            onClick={fetchProject}
            className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-red-900/60 hover:bg-red-800/80 text-white text-xs font-semibold transition-colors cursor-pointer"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Retry</span>
          </button>
        </div>
      )}

      {/* Loading Skeleton */}
      {isLoading && !error && (
        <div className="space-y-6">
          <div className="h-40 bg-slate-900/60 rounded-2xl border border-slate-800/80 animate-pulse p-6" />
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="h-32 bg-slate-900/60 rounded-2xl border border-slate-800/80 animate-pulse p-6" />
            <div className="h-32 bg-slate-900/60 rounded-2xl border border-slate-800/80 animate-pulse p-6" />
            <div className="h-32 bg-slate-900/60 rounded-2xl border border-slate-800/80 animate-pulse p-6" />
          </div>
        </div>
      )}

      {/* Project Details Content */}
      {!isLoading && !error && project && (
        <div className="space-y-6">
          {/* Main Summary Card */}
          <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm p-6 sm:p-8 space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-6 border-b border-slate-800/80 gap-4">
              <div>
                <span className="text-xs uppercase tracking-wider font-bold text-indigo-400">
                  Construction Project Execution
                </span>
                <h2 className="text-xl font-bold text-white mt-1">{project.name}</h2>
              </div>
              <div>{renderStatusBadge(project.status)}</div>
            </div>

            {/* Metadata Grid */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
              <div className="p-4 rounded-xl bg-slate-950/50 border border-slate-800/60 space-y-1">
                <div className="flex items-center space-x-2 text-xs font-medium text-slate-400">
                  <Key className="w-3.5 h-3.5 text-indigo-400" />
                  <span>Project ID</span>
                </div>
                <p className="text-xs font-mono font-semibold text-slate-200 truncate">
                  {project.id}
                </p>
              </div>

              <div className="p-4 rounded-xl bg-slate-950/50 border border-slate-800/60 space-y-1">
                <div className="flex items-center space-x-2 text-xs font-medium text-slate-400">
                  <Calendar className="w-3.5 h-3.5 text-indigo-400" />
                  <span>Created Date</span>
                </div>
                <p className="text-sm font-semibold text-slate-200">
                  {formatDate(project.created_at)}
                </p>
              </div>

              <div className="p-4 rounded-xl bg-slate-950/50 border border-slate-800/60 space-y-1">
                <div className="flex items-center space-x-2 text-xs font-medium text-slate-400">
                  <Clock className="w-3.5 h-3.5 text-indigo-400" />
                  <span>Last Updated</span>
                </div>
                <p className="text-sm font-semibold text-slate-200">
                  {formatDate(project.updated_at)}
                </p>
              </div>
            </div>
          </div>

          {/* Relationship References Grid */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 p-6 space-y-3 shadow-lg">
              <div className="flex items-center space-x-2 text-xs font-bold uppercase tracking-wider text-slate-400">
                <UserIcon className="w-4 h-4 text-indigo-400" />
                <span>Customer Reference</span>
              </div>
              <div>
                <p className="text-base font-bold text-white">
                  {customerName || 'Customer'}
                </p>
                <p className="text-xs font-mono text-slate-400 mt-1 truncate">
                  ID: {project.customer_id}
                </p>
              </div>
            </div>

            <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 p-6 space-y-3 shadow-lg">
              <div className="flex items-center space-x-2 text-xs font-bold uppercase tracking-wider text-slate-400">
                <Building2 className="w-4 h-4 text-indigo-400" />
                <span>Building Reference</span>
              </div>
              <div>
                <p className="text-base font-bold text-white">
                  {buildingName || 'Building'}
                </p>
                <p className="text-xs font-mono text-slate-400 mt-1 truncate">
                  ID: {project.building_id}
                </p>
              </div>
            </div>

            <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 p-6 space-y-3 shadow-lg">
              <div className="flex items-center space-x-2 text-xs font-bold uppercase tracking-wider text-slate-400">
                <FileText className="w-4 h-4 text-indigo-400" />
                <span>Quotation Reference</span>
              </div>
              <div>
                <p className="text-base font-bold text-indigo-300 font-mono">
                  {quotationNumber || 'Accepted Quotation'}
                </p>
                <p className="text-xs font-mono text-slate-400 mt-1 truncate">
                  ID: {project.quotation_id}
                </p>
              </div>
            </div>
          </div>

          {/* Construction Progress Section */}
          <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm p-6 sm:p-8 space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-800/80 gap-3">
              <div>
                <h2 className="text-lg font-bold text-white flex items-center gap-2.5">
                  <Layers className="w-5 h-5 text-indigo-400" />
                  <span>Construction Progress</span>
                </h2>
                <p className="text-xs text-slate-400 mt-1">
                  Sequential execution stages for painting project workflow.
                </p>
              </div>
            </div>

            {/* Read-Only Project Progress Summary Card */}
            <div className="p-5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-4">
              <div className="flex items-center space-x-2 text-xs font-bold uppercase tracking-wider text-indigo-400">
                <Activity className="w-4 h-4 text-indigo-400" />
                <span>Progress Summary</span>
              </div>

              {/* Progress Loading */}
              {isProgressLoading && (
                <div className="h-16 bg-slate-800/40 rounded-lg animate-pulse" />
              )}

              {/* Progress Error */}
              {progressError && !isProgressLoading && (
                <div className="p-3 rounded-lg bg-red-950/50 border border-red-800/80 text-red-200 text-xs flex items-center justify-between">
                  <span>{progressError}</span>
                  <button
                    onClick={() => fetchProgress(project_id!)}
                    className="inline-flex items-center space-x-1.5 px-2.5 py-1 rounded-md bg-red-900/60 hover:bg-red-800/80 text-white text-xs font-semibold transition-colors cursor-pointer"
                  >
                    <RefreshCw className="w-3 h-3" />
                    <span>Retry Summary</span>
                  </button>
                </div>
              )}

              {/* Progress Summary Data */}
              {!isProgressLoading && !progressError && progress && (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-1">
                  <div className="p-3.5 rounded-lg bg-slate-900/80 border border-slate-800/60 space-y-1">
                    <span className="text-xs text-slate-400 font-medium">Completed Stages</span>
                    <p className="text-xl font-bold font-mono text-white">
                      {progress.completed_stages} <span className="text-slate-500 font-normal text-sm">/ {progress.total_stages}</span>
                    </p>
                  </div>

                  <div className="p-3.5 rounded-lg bg-slate-900/80 border border-slate-800/60 space-y-1">
                    <span className="text-xs text-slate-400 font-medium">Current Stage</span>
                    <div>
                      {progress.current_stage ? (
                        <div className="flex items-center space-x-2">
                          <span className="text-sm font-bold text-indigo-300">
                            {STAGE_NAME_MAP[progress.current_stage.stage] || progress.current_stage.stage}
                          </span>
                          {renderStageStatusBadge(progress.current_stage.status)}
                        </div>
                      ) : progress.total_stages > 0 && progress.completed_stages === progress.total_stages ? (
                        <span className="text-sm font-bold text-emerald-400 flex items-center space-x-1">
                          <CheckCircle2 className="w-4 h-4" />
                          <span>All construction stages completed</span>
                        </span>
                      ) : (
                        <span className="text-sm font-semibold text-slate-400">
                          Construction stages are not initialized
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Stage Action Error Banner */}
            {stageActionError && (
              <div className="p-4 rounded-xl bg-red-950/50 border border-red-800/80 text-red-200 text-sm flex items-center justify-between gap-4">
                <div className="flex items-center space-x-2.5">
                  <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
                  <span>{stageActionError}</span>
                </div>
                <button
                  onClick={() => setStageActionError(null)}
                  className="text-xs font-semibold text-red-300 hover:text-white cursor-pointer"
                >
                  Dismiss
                </button>
              </div>
            )}

            {/* Stage Loading State */}
            {isStagesLoading && (
              <div className="space-y-3 py-4">
                {[...Array(4)].map((_, i) => (
                  <div key={i} className="h-16 bg-slate-800/40 rounded-xl animate-pulse" />
                ))}
              </div>
            )}

            {/* Stage Error State */}
            {stageError && !isStagesLoading && (
              <div className="p-4 rounded-xl bg-red-950/50 border border-red-800/80 text-red-200 text-sm flex items-center justify-between">
                <span>{stageError}</span>
                <button
                  onClick={() => fetchStages(project_id!)}
                  className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-red-900/60 hover:bg-red-800/80 text-white text-xs font-semibold transition-colors cursor-pointer"
                >
                  <RefreshCw className="w-3.5 h-3.5" />
                  <span>Retry Stages</span>
                </button>
              </div>
            )}

            {/* Stages List */}
            {!isStagesLoading && !stageError && stages.length > 0 && (
              <div className="space-y-3">
                {stages.map((stage) => (
                  <div
                    key={stage.id}
                    className={`p-4 rounded-xl border transition-colors flex flex-col sm:flex-row sm:items-center justify-between gap-4 ${
                      stage.status === 'COMPLETED'
                        ? 'bg-slate-950/40 border-slate-800/60'
                        : stage.status === 'IN_PROGRESS'
                        ? 'bg-amber-950/20 border-amber-800/40'
                        : 'bg-slate-950/60 border-slate-800/80'
                    }`}
                  >
                    <div className="flex items-start sm:items-center space-x-3.5">
                      <div className="w-8 h-8 rounded-lg bg-slate-800/80 border border-slate-700/60 text-slate-300 font-mono text-xs font-bold flex items-center justify-center shrink-0">
                        {String(stage.sequence).padStart(2, '0')}
                      </div>
                      <div>
                        <div className="flex items-center space-x-2.5">
                          <h3 className="text-sm font-bold text-white">
                            {STAGE_NAME_MAP[stage.stage] || stage.stage}
                          </h3>
                          {renderStageStatusBadge(stage.status)}
                        </div>
                        <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-slate-400 mt-1">
                          {stage.started_at && (
                            <span>
                              Started: <strong className="text-slate-300">{formatDate(stage.started_at)}</strong>
                            </span>
                          )}
                          {stage.completed_at && (
                            <span>
                              Completed: <strong className="text-slate-300">{formatDate(stage.completed_at)}</strong>
                            </span>
                          )}
                        </div>
                      </div>
                    </div>

                    {/* Stage Action Controls */}
                    <div className="flex items-center space-x-2 shrink-0">
                      {stage.status === 'PENDING' && (
                        <button
                          onClick={() => handleStartStage(stage.id)}
                          disabled={executingStageId === stage.id}
                          className="inline-flex items-center space-x-1.5 px-3.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-semibold transition-colors cursor-pointer disabled:cursor-not-allowed"
                          aria-label={`Start ${STAGE_NAME_MAP[stage.stage] || stage.stage} stage`}
                        >
                          <Play className="w-3.5 h-3.5 fill-current" />
                          <span>{executingStageId === stage.id ? 'Starting...' : 'Start Stage'}</span>
                        </button>
                      )}

                      {stage.status === 'IN_PROGRESS' && (
                        <button
                          onClick={() => handleCompleteStage(stage.id)}
                          disabled={executingStageId === stage.id}
                          className="inline-flex items-center space-x-1.5 px-3.5 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white text-xs font-semibold transition-colors cursor-pointer disabled:cursor-not-allowed"
                          aria-label={`Complete ${STAGE_NAME_MAP[stage.stage] || stage.stage} stage`}
                        >
                          <Check className="w-3.5 h-3.5" />
                          <span>{executingStageId === stage.id ? 'Completing...' : 'Complete Stage'}</span>
                        </button>
                      )}

                      {stage.status === 'COMPLETED' && (
                        <span className="text-xs text-emerald-400 font-semibold flex items-center space-x-1">
                          <CheckCircle2 className="w-4 h-4" />
                          <span>Finished</span>
                        </span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Project Materials Section */}
          <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm p-6 sm:p-8 space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-800/80 gap-4">
              <div>
                <h2 className="text-lg font-bold text-white flex items-center gap-2.5">
                  <Boxes className="w-5 h-5 text-indigo-400" />
                  <span>Project Materials</span>
                </h2>
                <p className="text-xs text-slate-400 mt-1">
                  Site material delivery and consumption tracking.
                </p>
              </div>

              <button
                onClick={handleOpenAddPMModal}
                className="inline-flex items-center space-x-2 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold transition-all shadow-lg hover:shadow-indigo-500/25 cursor-pointer self-start sm:self-auto"
              >
                <Plus className="w-4 h-4" />
                <span>Record Material</span>
              </button>
            </div>

            {/* PM Action Error Banner */}
            {pmActionError && (
              <div className="p-4 rounded-xl bg-red-950/50 border border-red-800/80 text-red-200 text-sm flex items-center justify-between gap-4">
                <div className="flex items-center space-x-2.5">
                  <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
                  <span>{pmActionError}</span>
                </div>
                <button
                  onClick={() => setPmActionError(null)}
                  className="text-xs font-semibold text-red-300 hover:text-white cursor-pointer"
                >
                  Dismiss
                </button>
              </div>
            )}

            {/* PM Loading State */}
            {isPMsLoading && (
              <div className="space-y-3 py-2">
                {[...Array(3)].map((_, i) => (
                  <div key={i} className="h-16 bg-slate-800/40 rounded-xl animate-pulse" />
                ))}
              </div>
            )}

            {/* PM Error State */}
            {pmError && !isPMsLoading && (
              <div className="p-4 rounded-xl bg-red-950/50 border border-red-800/80 text-red-200 text-sm flex items-center justify-between">
                <span>{pmError}</span>
                <button
                  onClick={() => fetchProjectMaterials(project_id!)}
                  className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-red-900/60 hover:bg-red-800/80 text-white text-xs font-semibold transition-colors cursor-pointer"
                >
                  <RefreshCw className="w-3.5 h-3.5" />
                  <span>Retry Materials</span>
                </button>
              </div>
            )}

            {/* PM Empty State */}
            {!isPMsLoading && !pmError && projectMaterials.length === 0 && (
              <div className="p-8 text-center rounded-xl bg-slate-950/40 border border-slate-800/60 space-y-3">
                <Boxes className="w-10 h-10 text-slate-600 mx-auto shrink-0" />
                <div>
                  <h3 className="text-sm font-bold text-white">No site material records</h3>
                  <p className="text-xs text-slate-400 mt-1">
                    No site material tracking records have been added to this project yet.
                  </p>
                </div>
                <button
                  onClick={handleOpenAddPMModal}
                  className="inline-flex items-center space-x-2 px-3.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold transition-colors cursor-pointer"
                >
                  <Plus className="w-3.5 h-3.5" />
                  <span>Record First Material</span>
                </button>
              </div>
            )}

            {/* PM List Cards */}
            {!isPMsLoading && !pmError && projectMaterials.length > 0 && (
              <div className="space-y-3">
                {projectMaterials.map((pm) => (
                  <div
                    key={pm.id}
                    className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/80 flex flex-col sm:flex-row sm:items-center justify-between gap-4"
                  >
                    <div className="space-y-1">
                      <div className="flex items-center space-x-2">
                        <h3 className="text-sm font-bold text-white">
                          {pm.material_name || 'Material Item'}
                        </h3>
                        {pm.material_category && (
                          <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-indigo-950/70 text-indigo-300 border border-indigo-800/60">
                            {pm.material_category}
                          </span>
                        )}
                      </div>
                      <p className="text-xs text-slate-400">
                        Unit: <strong className="text-slate-300">{pm.material_unit || 'N/A'}</strong>
                      </p>
                    </div>

                    {/* Quantities Display */}
                    <div className="flex items-center gap-4 sm:gap-6 text-xs shrink-0">
                      <div className="text-center sm:text-right">
                        <span className="text-slate-400 font-medium block">Delivered</span>
                        <span className="font-mono font-bold text-slate-200 text-sm">
                          {pm.delivered_quantity}
                        </span>
                      </div>

                      <div className="text-center sm:text-right">
                        <span className="text-slate-400 font-medium block">Consumed</span>
                        <span className="font-mono font-bold text-amber-300 text-sm">
                          {pm.consumed_quantity}
                        </span>
                      </div>

                      <div className="text-center sm:text-right p-2 rounded-lg bg-slate-900/90 border border-slate-800">
                        <span className="text-slate-400 font-medium block">Remaining</span>
                        <span className="font-mono font-bold text-emerald-400 text-sm">
                          {pm.remaining_quantity}
                        </span>
                      </div>

                      <div className="flex items-center space-x-1 pl-2 border-l border-slate-800/80">
                        <button
                          onClick={() => handleOpenEditPMModal(pm)}
                          className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white transition-colors cursor-pointer"
                          aria-label={`Edit ${pm.material_name || 'Material'}`}
                        >
                          <Pencil className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => handleOpenDeletePMModal(pm)}
                          className="p-1.5 rounded-lg bg-slate-800 hover:bg-red-950 text-slate-300 hover:text-red-400 transition-colors cursor-pointer"
                          aria-label={`Delete ${pm.material_name || 'Material'}`}
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Project Labour Section */}
          <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm p-6 sm:p-8 space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-800/80 gap-4">
              <div>
                <h2 className="text-lg font-bold text-white flex items-center gap-2.5">
                  <Users className="w-5 h-5 text-indigo-400" />
                  <span>Project Labour</span>
                </h2>
                <p className="text-xs text-slate-400 mt-1">
                  Site labour requirement allocation and tracking.
                </p>
              </div>

              <button
                onClick={handleOpenAddPLModal}
                className="inline-flex items-center space-x-2 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold transition-all shadow-lg hover:shadow-indigo-500/25 cursor-pointer self-start sm:self-auto"
              >
                <Plus className="w-4 h-4" />
                <span>Assign Labour</span>
              </button>
            </div>

            {/* PL Action Error Banner */}
            {plActionError && (
              <div className="p-4 rounded-xl bg-red-950/50 border border-red-800/80 text-red-200 text-sm flex items-center justify-between gap-4">
                <div className="flex items-center space-x-2.5">
                  <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
                  <span>{plActionError}</span>
                </div>
                <button
                  onClick={() => setPlActionError(null)}
                  className="text-xs font-semibold text-red-300 hover:text-white cursor-pointer"
                >
                  Dismiss
                </button>
              </div>
            )}

            {/* PL Loading State */}
            {isPLsLoading && (
              <div className="space-y-3 py-2">
                {[...Array(3)].map((_, i) => (
                  <div key={i} className="h-16 bg-slate-800/40 rounded-xl animate-pulse" />
                ))}
              </div>
            )}

            {/* PL Error State */}
            {plError && !isPLsLoading && (
              <div className="p-4 rounded-xl bg-red-950/50 border border-red-800/80 text-red-200 text-sm flex items-center justify-between">
                <span>{plError}</span>
                <button
                  onClick={() => fetchProjectLabour(project_id!)}
                  className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-red-900/60 hover:bg-red-800/80 text-white text-xs font-semibold transition-colors cursor-pointer"
                >
                  <RefreshCw className="w-3.5 h-3.5" />
                  <span>Retry Labour</span>
                </button>
              </div>
            )}

            {/* PL Empty State */}
            {!isPLsLoading && !plError && projectLabour.length === 0 && (
              <div className="p-8 text-center rounded-xl bg-slate-950/40 border border-slate-800/60 space-y-3">
                <HardHat className="w-10 h-10 text-slate-600 mx-auto shrink-0" />
                <div>
                  <h3 className="text-sm font-bold text-white">No labour assignments</h3>
                  <p className="text-xs text-slate-400 mt-1">
                    No site labour requirements have been recorded for this project yet.
                  </p>
                </div>
                <button
                  onClick={handleOpenAddPLModal}
                  className="inline-flex items-center space-x-2 px-3.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold transition-colors cursor-pointer"
                >
                  <Plus className="w-3.5 h-3.5" />
                  <span>Assign First Labour</span>
                </button>
              </div>
            )}

            {/* PL List Cards */}
            {!isPLsLoading && !plError && projectLabour.length > 0 && (
              <div className="space-y-3">
                {projectLabour.map((pl) => (
                  <div
                    key={pl.id}
                    className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/80 flex flex-col sm:flex-row sm:items-center justify-between gap-4"
                  >
                    <div className="space-y-1">
                      <div className="flex items-center space-x-2">
                        <h3 className="text-sm font-bold text-white">
                          {pl.role_name || 'Labour Role'}
                        </h3>
                        {pl.work_type_name && (
                          <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-indigo-950/70 text-indigo-300 border border-indigo-800/60">
                            {pl.work_type_name}
                          </span>
                        )}
                      </div>
                      {pl.rate_amount !== null && pl.rate_amount !== undefined && (
                        <p className="text-xs text-slate-400">
                          Rate Standard:{' '}
                          <strong className="text-slate-300 font-mono">
                            {pl.rate_amount} / {pl.rate_unit || 'UNIT'}
                          </strong>
                        </p>
                      )}
                    </div>

                    {/* Quantity Display */}
                    <div className="flex items-center gap-4 text-xs shrink-0">
                      <div className="text-center sm:text-right p-2 rounded-lg bg-slate-900/90 border border-slate-800">
                        <span className="text-slate-400 font-medium block">Planned Allocation</span>
                        <span className="font-mono font-bold text-indigo-300 text-sm">
                          {pl.planned_quantity}
                        </span>
                      </div>

                      <div className="flex items-center space-x-1 pl-2 border-l border-slate-800/80">
                        <button
                          onClick={() => handleOpenEditPLModal(pl)}
                          className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white transition-colors cursor-pointer"
                          aria-label={`Edit ${pl.role_name || 'Labour'}`}
                        >
                          <Pencil className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => handleOpenDeletePLModal(pl)}
                          className="p-1.5 rounded-lg bg-slate-800 hover:bg-red-950 text-slate-300 hover:text-red-400 transition-colors cursor-pointer"
                          aria-label={`Delete ${pl.role_name || 'Labour'}`}
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Project Expenses Section */}
          <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm p-6 sm:p-8 space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-800/80 gap-4">
              <div>
                <h2 className="text-lg font-bold text-white flex items-center gap-2.5">
                  <Receipt className="w-5 h-5 text-indigo-400" />
                  <span>Project Expenses</span>
                </h2>
                <p className="text-xs text-slate-400 mt-1">
                  Site operational cost tracking and recording.
                </p>
              </div>

              <button
                onClick={handleOpenAddExpModal}
                className="inline-flex items-center space-x-2 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold transition-all shadow-lg hover:shadow-indigo-500/25 cursor-pointer self-start sm:self-auto"
              >
                <Plus className="w-4 h-4" />
                <span>Record Expense</span>
              </button>
            </div>

            {/* Expense Action Error Banner */}
            {expActionError && (
              <div className="p-4 rounded-xl bg-red-950/50 border border-red-800/80 text-red-200 text-sm flex items-center justify-between gap-4">
                <div className="flex items-center space-x-2.5">
                  <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
                  <span>{expActionError}</span>
                </div>
                <button
                  onClick={() => setExpActionError(null)}
                  className="text-xs font-semibold text-red-300 hover:text-white cursor-pointer"
                >
                  Dismiss
                </button>
              </div>
            )}

            {/* Expense Loading State */}
            {isExpsLoading && (
              <div className="space-y-3 py-2">
                {[...Array(3)].map((_, i) => (
                  <div key={i} className="h-16 bg-slate-800/40 rounded-xl animate-pulse" />
                ))}
              </div>
            )}

            {/* Expense Error State */}
            {expError && !isExpsLoading && (
              <div className="p-4 rounded-xl bg-red-950/50 border border-red-800/80 text-red-200 text-sm flex items-center justify-between">
                <span>{expError}</span>
                <button
                  onClick={() => fetchProjectExpenses(project_id!)}
                  className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-red-900/60 hover:bg-red-800/80 text-white text-xs font-semibold transition-colors cursor-pointer"
                >
                  <RefreshCw className="w-3.5 h-3.5" />
                  <span>Retry Expenses</span>
                </button>
              </div>
            )}

            {/* Expense Empty State */}
            {!isExpsLoading && !expError && projectExpenses.length === 0 && (
              <div className="p-8 text-center rounded-xl bg-slate-950/40 border border-slate-800/60 space-y-3">
                <Receipt className="w-10 h-10 text-slate-600 mx-auto shrink-0" />
                <div>
                  <h3 className="text-sm font-bold text-white">No project expenses recorded</h3>
                  <p className="text-xs text-slate-400 mt-1">
                    No project expenses have been recorded yet.
                  </p>
                </div>
                <button
                  onClick={handleOpenAddExpModal}
                  className="inline-flex items-center space-x-2 px-3.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold transition-colors cursor-pointer"
                >
                  <Plus className="w-3.5 h-3.5" />
                  <span>Record First Expense</span>
                </button>
              </div>
            )}

            {/* Expense List Cards */}
            {!isExpsLoading && !expError && projectExpenses.length > 0 && (
              <div className="space-y-3">
                {projectExpenses.map((exp) => (
                  <div
                    key={exp.id}
                    className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/80 flex flex-col sm:flex-row sm:items-center justify-between gap-4"
                  >
                    <div className="space-y-1">
                      <div className="flex items-center space-x-2">
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-indigo-950/70 text-indigo-300 border border-indigo-800/60">
                          {exp.category}
                        </span>
                        <span className="text-xs text-slate-400 font-mono">
                          {formatSimpleDate(exp.expense_date)}
                        </span>
                      </div>
                      <p className="text-sm font-semibold text-white">
                        {exp.description}
                      </p>
                    </div>

                    {/* Individual Amount Display */}
                    <div className="flex items-center gap-4 text-xs shrink-0">
                      <div className="text-center sm:text-right p-2.5 rounded-lg bg-slate-900/90 border border-slate-800">
                        <span className="text-slate-400 font-medium block text-[10px]">Expense Amount</span>
                        <span className="font-mono font-bold text-amber-300 text-base">
                          ${exp.amount.toFixed(2)}
                        </span>
                      </div>

                      <div className="flex items-center space-x-1 pl-2 border-l border-slate-800/80">
                        <button
                          onClick={() => handleOpenEditExpModal(exp)}
                          className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white transition-colors cursor-pointer"
                          aria-label={`Edit ${exp.category} expense`}
                        >
                          <Pencil className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => handleOpenDeleteExpModal(exp)}
                          className="p-1.5 rounded-lg bg-slate-800 hover:bg-red-950 text-slate-300 hover:text-red-400 transition-colors cursor-pointer"
                          aria-label={`Delete ${exp.category} expense`}
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Project Workers Section */}
          <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm p-6 sm:p-8 space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-800/80 gap-4">
              <div>
                <h2 className="text-lg font-bold text-white flex items-center gap-2.5">
                  <UserCheck className="w-5 h-5 text-indigo-400" />
                  <span>Project Workers</span>
                </h2>
                <p className="text-xs text-slate-400 mt-1">
                  Site worker personnel assignment and role allocation.
                </p>
              </div>

              <button
                onClick={handleOpenAddWorkerModal}
                className="inline-flex items-center space-x-2 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold transition-all shadow-lg hover:shadow-indigo-500/25 cursor-pointer self-start sm:self-auto"
              >
                <Plus className="w-4 h-4" />
                <span>Assign Worker</span>
              </button>
            </div>

            {/* Worker Action Error Banner */}
            {workerActionError && (
              <div className="p-4 rounded-xl bg-red-950/50 border border-red-800/80 text-red-200 text-sm flex items-center justify-between gap-4">
                <div className="flex items-center space-x-2.5">
                  <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
                  <span>{workerActionError}</span>
                </div>
                <button
                  onClick={() => setWorkerActionError(null)}
                  className="text-xs font-semibold text-red-300 hover:text-white cursor-pointer"
                >
                  Dismiss
                </button>
              </div>
            )}

            {/* Worker Loading State */}
            {isWorkersLoading && (
              <div className="space-y-3 py-2">
                {[...Array(3)].map((_, i) => (
                  <div key={i} className="h-16 bg-slate-800/40 rounded-xl animate-pulse" />
                ))}
              </div>
            )}

            {/* Worker Error State */}
            {workerError && !isWorkersLoading && (
              <div className="p-4 rounded-xl bg-red-950/50 border border-red-800/80 text-red-200 text-sm flex items-center justify-between">
                <span>{workerError}</span>
                <button
                  onClick={() => fetchProjectWorkers(project_id!)}
                  className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-red-900/60 hover:bg-red-800/80 text-white text-xs font-semibold transition-colors cursor-pointer"
                >
                  <RefreshCw className="w-3.5 h-3.5" />
                  <span>Retry Workers</span>
                </button>
              </div>
            )}

            {/* Worker Empty State */}
            {!isWorkersLoading && !workerError && projectWorkers.length === 0 && (
              <div className="p-8 text-center rounded-xl bg-slate-950/40 border border-slate-800/60 space-y-3">
                <UserCheck className="w-10 h-10 text-slate-600 mx-auto shrink-0" />
                <div>
                  <h3 className="text-sm font-bold text-white">No assigned project workers</h3>
                  <p className="text-xs text-slate-400 mt-1">
                    No workers have been assigned to this project yet.
                  </p>
                </div>
                <button
                  onClick={handleOpenAddWorkerModal}
                  className="inline-flex items-center space-x-2 px-3.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold transition-colors cursor-pointer"
                >
                  <Plus className="w-3.5 h-3.5" />
                  <span>Assign First Worker</span>
                </button>
              </div>
            )}

            {/* Worker List Cards */}
            {!isWorkersLoading && !workerError && projectWorkers.length > 0 && (
              <div className="space-y-3">
                {projectWorkers.map((w) => (
                  <div
                    key={w.id}
                    className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/80 flex flex-col sm:flex-row sm:items-center justify-between gap-4"
                  >
                    <div className="space-y-1">
                      <div className="flex items-center space-x-2">
                        <h3 className="text-sm font-bold text-white">
                          {w.name}
                        </h3>
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-indigo-950/70 text-indigo-300 border border-indigo-800/60">
                          {getWorkerRoleName(w)}
                        </span>
                      </div>
                      <div className="flex items-center space-x-2 text-xs text-slate-400">
                        <Phone className="w-3.5 h-3.5 text-indigo-400" />
                        <span className="font-mono text-slate-300">{w.phone}</span>
                      </div>
                    </div>

                    {/* Metadata & Actions */}
                    <div className="flex items-center gap-4 text-xs shrink-0">
                      <div className="text-center sm:text-right">
                        <span className="text-slate-400 text-[10px] block">Assigned Date</span>
                        <span className="font-mono text-slate-300 text-xs">
                          {formatSimpleDate(w.created_at)}
                        </span>
                      </div>

                      <div className="flex items-center space-x-1 pl-2 border-l border-slate-800/80">
                        <button
                          onClick={() => handleOpenEditWorkerModal(w)}
                          className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white transition-colors cursor-pointer"
                          aria-label={`Edit ${w.name}`}
                        >
                          <Pencil className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => handleOpenDeleteWorkerModal(w)}
                          className="p-1.5 rounded-lg bg-slate-800 hover:bg-red-950 text-slate-300 hover:text-red-400 transition-colors cursor-pointer"
                          aria-label={`Delete ${w.name}`}
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}

      {/* Add PM Modal */}
      {isAddPMModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm">
          <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-6 space-y-6">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <h3 className="text-lg font-bold text-white flex items-center gap-2">
                <Boxes className="w-5 h-5 text-indigo-400" />
                <span>Record Site Material</span>
              </h3>
              <button
                onClick={() => setIsAddPMModalOpen(false)}
                className="text-slate-400 hover:text-white cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleAddPMSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                  Select Material Catalog Item
                </label>
                <select
                  value={formMaterialId}
                  onChange={(e) => setFormMaterialId(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-sm focus:outline-none focus:border-indigo-500"
                  required
                >
                  <option value="">-- Choose Material --</option>
                  {catalogMaterials.map((mat) => (
                    <option key={mat.id} value={mat.id}>
                      {mat.name} ({mat.category} - {mat.unit})
                    </option>
                  ))}
                </select>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                    Delivered Quantity
                  </label>
                  <input
                    type="number"
                    step="any"
                    min="0"
                    value={formDelivered}
                    onChange={(e) => setFormDelivered(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white font-mono text-sm focus:outline-none focus:border-indigo-500"
                    required
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                    Consumed Quantity
                  </label>
                  <input
                    type="number"
                    step="any"
                    min="0"
                    value={formConsumed}
                    onChange={(e) => setFormConsumed(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white font-mono text-sm focus:outline-none focus:border-indigo-500"
                    required
                  />
                </div>
              </div>

              <div className="flex items-center justify-end space-x-3 pt-4 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setIsAddPMModalOpen(false)}
                  className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isPMSubmitting}
                  className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-bold cursor-pointer"
                >
                  {isPMSubmitting ? 'Saving...' : 'Save Record'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Edit PM Modal */}
      {isEditPMModalOpen && selectedPM && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm">
          <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-6 space-y-6">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <div>
                <h3 className="text-lg font-bold text-white flex items-center gap-2">
                  <Pencil className="w-5 h-5 text-indigo-400" />
                  <span>Update Material Quantities</span>
                </h3>
                <p className="text-xs text-indigo-300 mt-1 font-semibold">
                  {selectedPM.material_name || 'Material'}
                </p>
              </div>
              <button
                onClick={() => {
                  setIsEditPMModalOpen(false);
                  setSelectedPM(null);
                }}
                className="text-slate-400 hover:text-white cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleEditPMSubmit} className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                    Delivered Quantity
                  </label>
                  <input
                    type="number"
                    step="any"
                    min="0"
                    value={formDelivered}
                    onChange={(e) => setFormDelivered(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white font-mono text-sm focus:outline-none focus:border-indigo-500"
                    required
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                    Consumed Quantity
                  </label>
                  <input
                    type="number"
                    step="any"
                    min="0"
                    value={formConsumed}
                    onChange={(e) => setFormConsumed(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white font-mono text-sm focus:outline-none focus:border-indigo-500"
                    required
                  />
                </div>
              </div>

              <div className="flex items-center justify-end space-x-3 pt-4 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => {
                    setIsEditPMModalOpen(false);
                    setSelectedPM(null);
                  }}
                  className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isPMSubmitting}
                  className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-bold cursor-pointer"
                >
                  {isPMSubmitting ? 'Updating...' : 'Update Quantities'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Delete PM Confirmation Modal */}
      {isDeletePMModalOpen && selectedPM && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm">
          <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-6 space-y-6">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <h3 className="text-lg font-bold text-red-400 flex items-center gap-2">
                <Trash2 className="w-5 h-5" />
                <span>Delete Material Record</span>
              </h3>
              <button
                onClick={() => {
                  setIsDeletePMModalOpen(false);
                  setSelectedPM(null);
                }}
                className="text-slate-400 hover:text-white cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <p className="text-sm text-slate-300">
              Are you sure you want to delete the tracking record for{' '}
              <strong className="text-white">{selectedPM.material_name || 'this material'}</strong>? This action cannot be undone.
            </p>

            <div className="flex items-center justify-end space-x-3 pt-4 border-t border-slate-800">
              <button
                type="button"
                onClick={() => {
                  setIsDeletePMModalOpen(false);
                  setSelectedPM(null);
                }}
                className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold cursor-pointer"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleDeletePMConfirm}
                disabled={isPMSubmitting}
                className="px-4 py-2 rounded-xl bg-red-600 hover:bg-red-500 disabled:opacity-50 text-white text-xs font-bold cursor-pointer"
              >
                {isPMSubmitting ? 'Deleting...' : 'Delete Record'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Add PL Modal */}
      {isAddPLModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm">
          <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-6 space-y-6">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <h3 className="text-lg font-bold text-white flex items-center gap-2">
                <Users className="w-5 h-5 text-indigo-400" />
                <span>Assign Project Labour</span>
              </h3>
              <button
                onClick={() => setIsAddPLModalOpen(false)}
                className="text-slate-400 hover:text-white cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleAddPLSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                  Labour Role
                </label>
                <select
                  value={formRoleId}
                  onChange={(e) => handleRoleOrWorkTypeChange(e.target.value, formWorkTypeId)}
                  className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-sm focus:outline-none focus:border-indigo-500"
                  required
                >
                  <option value="">-- Select Role --</option>
                  {labourRoles.map((role) => (
                    <option key={role.id} value={role.id}>
                      {role.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                  Work Type
                </label>
                <select
                  value={formWorkTypeId}
                  onChange={(e) => handleRoleOrWorkTypeChange(formRoleId, e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-sm focus:outline-none focus:border-indigo-500"
                  required
                >
                  <option value="">-- Select Work Type --</option>
                  {labourWorkTypes.map((wt) => (
                    <option key={wt.id} value={wt.id}>
                      {wt.name}
                    </option>
                  ))}
                </select>
              </div>

              {formRoleId && formWorkTypeId && (
                <div>
                  <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                    Matched Labour Rate
                  </label>
                  {formRateId ? (
                    <div className="p-3 rounded-xl bg-slate-950 border border-slate-800 text-xs font-mono text-indigo-300">
                      Rate: {labourRates.find((r) => r.id === formRateId)?.rate} / {labourRates.find((r) => r.id === formRateId)?.unit || 'UNIT'}
                    </div>
                  ) : (
                    <div className="p-3 rounded-xl bg-amber-950/40 border border-amber-800/60 text-xs text-amber-300">
                      No predefined rate found for this role & work type combination.
                    </div>
                  )}
                </div>
              )}

              <div>
                <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                  Planned Quantity / Head Count
                </label>
                <input
                  type="number"
                  step="any"
                  min="0.1"
                  value={formPlannedQuantity}
                  onChange={(e) => setFormPlannedQuantity(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white font-mono text-sm focus:outline-none focus:border-indigo-500"
                  required
                />
              </div>

              <div className="flex items-center justify-end space-x-3 pt-4 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setIsAddPLModalOpen(false)}
                  className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isPLSubmitting || !formRateId}
                  className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-bold cursor-pointer"
                >
                  {isPLSubmitting ? 'Assigning...' : 'Assign Labour'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Edit PL Modal */}
      {isEditPLModalOpen && selectedPL && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm">
          <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-6 space-y-6">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <div>
                <h3 className="text-lg font-bold text-white flex items-center gap-2">
                  <Pencil className="w-5 h-5 text-indigo-400" />
                  <span>Update Labour Allocation</span>
                </h3>
                <p className="text-xs text-indigo-300 mt-1 font-semibold">
                  {selectedPL.role_name} — {selectedPL.work_type_name}
                </p>
              </div>
              <button
                onClick={() => {
                  setIsEditPLModalOpen(false);
                  setSelectedPL(null);
                }}
                className="text-slate-400 hover:text-white cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleEditPLSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                  Planned Quantity / Head Count
                </label>
                <input
                  type="number"
                  step="any"
                  min="0.1"
                  value={formPlannedQuantity}
                  onChange={(e) => setFormPlannedQuantity(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white font-mono text-sm focus:outline-none focus:border-indigo-500"
                  required
                />
              </div>

              <div className="flex items-center justify-end space-x-3 pt-4 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => {
                    setIsEditPLModalOpen(false);
                    setSelectedPL(null);
                  }}
                  className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isPLSubmitting}
                  className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-bold cursor-pointer"
                >
                  {isPLSubmitting ? 'Updating...' : 'Update Quantity'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Delete PL Confirmation Modal */}
      {isDeletePLModalOpen && selectedPL && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm">
          <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-6 space-y-6">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <h3 className="text-lg font-bold text-red-400 flex items-center gap-2">
                <Trash2 className="w-5 h-5" />
                <span>Delete Labour Assignment</span>
              </h3>
              <button
                onClick={() => {
                  setIsDeletePLModalOpen(false);
                  setSelectedPL(null);
                }}
                className="text-slate-400 hover:text-white cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <p className="text-sm text-slate-300">
              Are you sure you want to delete the labour requirement for{' '}
              <strong className="text-white">
                {selectedPL.role_name} ({selectedPL.work_type_name})
              </strong>? This action cannot be undone.
            </p>

            <div className="flex items-center justify-end space-x-3 pt-4 border-t border-slate-800">
              <button
                type="button"
                onClick={() => {
                  setIsDeletePLModalOpen(false);
                  setSelectedPL(null);
                }}
                className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold cursor-pointer"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleDeletePLConfirm}
                disabled={isPLSubmitting}
                className="px-4 py-2 rounded-xl bg-red-600 hover:bg-red-500 disabled:opacity-50 text-white text-xs font-bold cursor-pointer"
              >
                {isPLSubmitting ? 'Deleting...' : 'Delete Assignment'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Add Exp Modal */}
      {isAddExpModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm">
          <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-6 space-y-6">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <h3 className="text-lg font-bold text-white flex items-center gap-2">
                <Receipt className="w-5 h-5 text-indigo-400" />
                <span>Record Project Expense</span>
              </h3>
              <button
                onClick={() => setIsAddExpModalOpen(false)}
                className="text-slate-400 hover:text-white cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleAddExpSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                  Category
                </label>
                <input
                  type="text"
                  placeholder="e.g. Transport, Equipment Rental, Scaffolding"
                  value={formExpCategory}
                  onChange={(e) => setFormExpCategory(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-sm focus:outline-none focus:border-indigo-500"
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                  Description
                </label>
                <textarea
                  placeholder="Describe the operational site expense..."
                  value={formExpDescription}
                  onChange={(e) => setFormExpDescription(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-sm focus:outline-none focus:border-indigo-500 h-20"
                  required
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                    Amount ($)
                  </label>
                  <input
                    type="number"
                    step="any"
                    min="0.01"
                    placeholder="0.00"
                    value={formExpAmount}
                    onChange={(e) => setFormExpAmount(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white font-mono text-sm focus:outline-none focus:border-indigo-500"
                    required
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                    Expense Date
                  </label>
                  <input
                    type="date"
                    value={formExpDate}
                    onChange={(e) => setFormExpDate(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white font-mono text-sm focus:outline-none focus:border-indigo-500"
                    required
                  />
                </div>
              </div>

              <div className="flex items-center justify-end space-x-3 pt-4 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setIsAddExpModalOpen(false)}
                  className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isExpSubmitting}
                  className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-bold cursor-pointer"
                >
                  {isExpSubmitting ? 'Recording...' : 'Record Expense'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Edit Exp Modal */}
      {isEditExpModalOpen && selectedExp && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm">
          <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-6 space-y-6">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <div>
                <h3 className="text-lg font-bold text-white flex items-center gap-2">
                  <Pencil className="w-5 h-5 text-indigo-400" />
                  <span>Update Expense Record</span>
                </h3>
                <p className="text-xs text-indigo-300 mt-1 font-semibold">
                  {selectedExp.category}
                </p>
              </div>
              <button
                onClick={() => {
                  setIsEditExpModalOpen(false);
                  setSelectedExp(null);
                }}
                className="text-slate-400 hover:text-white cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleEditExpSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                  Category
                </label>
                <input
                  type="text"
                  value={formExpCategory}
                  onChange={(e) => setFormExpCategory(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-sm focus:outline-none focus:border-indigo-500"
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                  Description
                </label>
                <textarea
                  value={formExpDescription}
                  onChange={(e) => setFormExpDescription(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-sm focus:outline-none focus:border-indigo-500 h-20"
                  required
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                    Amount ($)
                  </label>
                  <input
                    type="number"
                    step="any"
                    min="0.01"
                    value={formExpAmount}
                    onChange={(e) => setFormExpAmount(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white font-mono text-sm focus:outline-none focus:border-indigo-500"
                    required
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                    Expense Date
                  </label>
                  <input
                    type="date"
                    value={formExpDate}
                    onChange={(e) => setFormExpDate(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white font-mono text-sm focus:outline-none focus:border-indigo-500"
                    required
                  />
                </div>
              </div>

              <div className="flex items-center justify-end space-x-3 pt-4 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => {
                    setIsEditExpModalOpen(false);
                    setSelectedExp(null);
                  }}
                  className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isExpSubmitting}
                  className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-bold cursor-pointer"
                >
                  {isExpSubmitting ? 'Updating...' : 'Update Expense'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Delete Exp Confirmation Modal */}
      {isDeleteExpModalOpen && selectedExp && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm">
          <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-6 space-y-6">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <h3 className="text-lg font-bold text-red-400 flex items-center gap-2">
                <Trash2 className="w-5 h-5" />
                <span>Delete Expense Record</span>
              </h3>
              <button
                onClick={() => {
                  setIsDeleteExpModalOpen(false);
                  setSelectedExp(null);
                }}
                className="text-slate-400 hover:text-white cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <p className="text-sm text-slate-300">
              Are you sure you want to delete the expense record for{' '}
              <strong className="text-white">{selectedExp.category} (${selectedExp.amount.toFixed(2)})</strong>? This action cannot be undone.
            </p>

            <div className="flex items-center justify-end space-x-3 pt-4 border-t border-slate-800">
              <button
                type="button"
                onClick={() => {
                  setIsDeleteExpModalOpen(false);
                  setSelectedExp(null);
                }}
                className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold cursor-pointer"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleDeleteExpConfirm}
                disabled={isExpSubmitting}
                className="px-4 py-2 rounded-xl bg-red-600 hover:bg-red-500 disabled:opacity-50 text-white text-xs font-bold cursor-pointer"
              >
                {isExpSubmitting ? 'Deleting...' : 'Delete Expense'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Add Worker Modal */}
      {isAddWorkerModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm">
          <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-6 space-y-6">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <h3 className="text-lg font-bold text-white flex items-center gap-2">
                <UserCheck className="w-5 h-5 text-indigo-400" />
                <span>Assign Project Worker</span>
              </h3>
              <button
                onClick={() => setIsAddWorkerModalOpen(false)}
                className="text-slate-400 hover:text-white cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleAddWorkerSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                  Worker Name
                </label>
                <input
                  type="text"
                  placeholder="e.g. John Doe"
                  value={formWorkerName}
                  onChange={(e) => setFormWorkerName(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-sm focus:outline-none focus:border-indigo-500"
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                  Phone Number
                </label>
                <input
                  type="text"
                  placeholder="e.g. +1 555-0199"
                  value={formWorkerPhone}
                  onChange={(e) => setFormWorkerPhone(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white font-mono text-sm focus:outline-none focus:border-indigo-500"
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                  Labour Role
                </label>
                <select
                  value={formWorkerRoleId}
                  onChange={(e) => setFormWorkerRoleId(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-sm focus:outline-none focus:border-indigo-500"
                  required
                >
                  <option value="">-- Select Labour Role --</option>
                  {labourRoles.map((role) => (
                    <option key={role.id} value={role.id}>
                      {role.name}
                    </option>
                  ))}
                </select>
              </div>

              <div className="flex items-center justify-end space-x-3 pt-4 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setIsAddWorkerModalOpen(false)}
                  className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isWorkerSubmitting}
                  className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-bold cursor-pointer"
                >
                  {isWorkerSubmitting ? 'Assigning...' : 'Assign Worker'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Edit Worker Modal */}
      {isEditWorkerModalOpen && selectedWorker && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm">
          <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-6 space-y-6">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <div>
                <h3 className="text-lg font-bold text-white flex items-center gap-2">
                  <Pencil className="w-5 h-5 text-indigo-400" />
                  <span>Update Worker Details</span>
                </h3>
                <p className="text-xs text-indigo-300 mt-1 font-semibold">
                  {selectedWorker.name}
                </p>
              </div>
              <button
                onClick={() => {
                  setIsEditWorkerModalOpen(false);
                  setSelectedWorker(null);
                }}
                className="text-slate-400 hover:text-white cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleEditWorkerSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                  Worker Name
                </label>
                <input
                  type="text"
                  value={formWorkerName}
                  onChange={(e) => setFormWorkerName(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-sm focus:outline-none focus:border-indigo-500"
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                  Phone Number
                </label>
                <input
                  type="text"
                  value={formWorkerPhone}
                  onChange={(e) => setFormWorkerPhone(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white font-mono text-sm focus:outline-none focus:border-indigo-500"
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                  Labour Role
                </label>
                <select
                  value={formWorkerRoleId}
                  onChange={(e) => setFormWorkerRoleId(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-sm focus:outline-none focus:border-indigo-500"
                  required
                >
                  <option value="">-- Select Labour Role --</option>
                  {labourRoles.map((role) => (
                    <option key={role.id} value={role.id}>
                      {role.name}
                    </option>
                  ))}
                </select>
              </div>

              <div className="flex items-center justify-end space-x-3 pt-4 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => {
                    setIsEditWorkerModalOpen(false);
                    setSelectedWorker(null);
                  }}
                  className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isWorkerSubmitting}
                  className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-bold cursor-pointer"
                >
                  {isWorkerSubmitting ? 'Updating...' : 'Update Worker'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Delete Worker Confirmation Modal */}
      {isDeleteWorkerModalOpen && selectedWorker && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm">
          <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-6 space-y-6">
            <div className="flex items-center justify-between pb-4 border-b border-slate-800">
              <h3 className="text-lg font-bold text-red-400 flex items-center gap-2">
                <Trash2 className="w-5 h-5" />
                <span>Delete Worker Record</span>
              </h3>
              <button
                onClick={() => {
                  setIsDeleteWorkerModalOpen(false);
                  setSelectedWorker(null);
                }}
                className="text-slate-400 hover:text-white cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <p className="text-sm text-slate-300">
              Are you sure you want to delete the worker assignment for{' '}
              <strong className="text-white">{selectedWorker.name}</strong>? This action cannot be undone.
            </p>

            <div className="flex items-center justify-end space-x-3 pt-4 border-t border-slate-800">
              <button
                type="button"
                onClick={() => {
                  setIsDeleteWorkerModalOpen(false);
                  setSelectedWorker(null);
                }}
                className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold cursor-pointer"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleDeleteWorkerConfirm}
                disabled={isWorkerSubmitting}
                className="px-4 py-2 rounded-xl bg-red-600 hover:bg-red-500 disabled:opacity-50 text-white text-xs font-bold cursor-pointer"
              >
                {isWorkerSubmitting ? 'Deleting...' : 'Delete Worker'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
