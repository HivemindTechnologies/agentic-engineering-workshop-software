import {
  createContext,
  useContext,
  useState,
  useCallback,
  useMemo,
  useEffect,
  type ReactNode,
} from 'react';
import {
  isTemplateLink as isTemplateLinkPure,
  resolveTemplateUrl as resolveTemplateUrlPure,
  resolveTemplateText as resolveTemplateTextPure,
  type TemplateParams,
} from './templateResolution';
import {
  getTenantIdsForEnv,
  getCurrentTenantId,
  setLastTenantIdForEnv,
  type TenantsByEnv,
  type LastTenantIdByEnv,
  type EnvValue,
} from './tenantsByEnvLogic';
import tenantsByEnvData from '../../generated/tenants-by-env.json';

const tenantsByEnv: TenantsByEnv = tenantsByEnvData as TenantsByEnv;

/** Static env values for the env picker. */
export const ENV_VALUES = ['prod', 'staging'] as const;
export type { EnvValue };

const DEFAULT_ENV: EnvValue = 'prod';

type Setter<T> = (prev: T) => T;

type SetTenantIdValue = Setter<string>;

export type { TemplateParams };

/**
 * Global state for architecture coordinates: dimensions (e.g. tenantId, env) used to resolve
 * template links and display.
 */
export type ArchitectureCoordinatesContextValue = {
  tenantId: string;
  setTenantId: (value: SetTenantIdValue) => void;
  tenantIds: readonly string[];
  isTenantSelected: boolean;
  env: EnvValue;
  setEnv: (value: Setter<EnvValue>) => void;
  templateParams: TemplateParams;
  isTemplateLink: (url: string) => boolean;
  resolveTemplateUrl: (url: string) => string;
  resolveTemplateText: (url: string) => string;
};

const ArchitectureCoordinatesContext = createContext<
  ArchitectureCoordinatesContextValue | undefined
>(undefined);

export function ArchitectureCoordinatesProvider({ children }: { children: ReactNode }) {
  const [lastTenantIdByEnv, setLastTenantIdByEnv] = useState<LastTenantIdByEnv>({});
  const [env, setEnvState] = useState<EnvValue>(DEFAULT_ENV);

  const tenantIds = useMemo(
    () => getTenantIdsForEnv(tenantsByEnv, env),
    [env],
  );

  const lastTenantForEnv = getCurrentTenantId(lastTenantIdByEnv, env, tenantIds);
  const tenantId = lastTenantForEnv ?? (tenantIds.length > 0 ? tenantIds[0] : '');
  const usedFirstTenantFallback =
    lastTenantForEnv === undefined && tenantIds.length > 0;

  const firstTenantId = tenantIds[0];
  useEffect(() => {
    if (usedFirstTenantFallback && firstTenantId !== undefined) {
      setLastTenantIdByEnv(prev => setLastTenantIdForEnv(prev, env, firstTenantId));
    }
  }, [usedFirstTenantFallback, env, firstTenantId]);

  const setTenantId = useCallback(
    (setter: SetTenantIdValue) => {
      setLastTenantIdByEnv(prev => {
        const available = getTenantIdsForEnv(tenantsByEnv, env);
        const current = getCurrentTenantId(prev, env, available) ?? '';
        const next = setter(current);
        return setLastTenantIdForEnv(prev, env, next);
      });
    },
    [env],
  );

  const setEnv = useCallback(
    (setter: Setter<EnvValue>) => setEnvState(prev => setter(prev)),
    [],
  );

  const isTenantSelected =
    tenantIds.length > 0 && tenantIds.includes(tenantId);
  const templateParams: TemplateParams = {
    env,
    ...(isTenantSelected ? { tenantId } : {}),
  };

  const isTemplateLink = useCallback(isTemplateLinkPure, []);
  const resolveTemplateUrl = useCallback(
    (url: string) => resolveTemplateUrlPure(url, templateParams),
    [templateParams],
  );
  const resolveTemplateText = useCallback(
    (url: string) => resolveTemplateTextPure(url, templateParams),
    [templateParams],
  );

  return (
    <ArchitectureCoordinatesContext.Provider
      value={{
        tenantId,
        setTenantId,
        tenantIds,
        isTenantSelected,
        env,
        setEnv,
        templateParams,
        isTemplateLink,
        resolveTemplateUrl,
        resolveTemplateText,
      }}
    >
      {children}
    </ArchitectureCoordinatesContext.Provider>
  );
}

export function useArchitectureCoordinates(): ArchitectureCoordinatesContextValue {
  const value = useContext(ArchitectureCoordinatesContext);
  if (value === undefined) {
    throw new Error(
      'useArchitectureCoordinates must be used within an ArchitectureCoordinatesProvider',
    );
  }
  return value;
}

export function useArchitectureCoordinatesOptional():
  | ArchitectureCoordinatesContextValue
  | undefined {
  return useContext(ArchitectureCoordinatesContext);
}

export function useTemplateParams(): TemplateParams {
  const value = useContext(ArchitectureCoordinatesContext);
  if (value === undefined) {
    throw new Error('useTemplateParams must be used within an ArchitectureCoordinatesProvider');
  }
  return value.templateParams;
}
