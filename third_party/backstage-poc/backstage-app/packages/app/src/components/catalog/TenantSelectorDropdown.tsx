import { Box, makeStyles } from '@material-ui/core';
import { CatalogAutocomplete } from '@backstage/plugin-catalog-react';
import { useArchitectureCoordinates } from './ArchitectureCoordinatesContext';

const useStyles = makeStyles(theme => ({
  tenantSelectorWrapper: {
    width: '100%',
    padding: theme.spacing(1.5, 2),
    backgroundColor: 'transparent',
    '& label, & .MuiFormLabel-root': {
      color: theme.palette.navigation.color,
    },
    '& .MuiFormControl-root': {
      width: '100%',
    },
  },
}));

export function TenantSelectorDropdown() {
  const classes = useStyles();
  const { tenantId, setTenantId, tenantIds } = useArchitectureCoordinates();

  return (
    <Box
      className={classes.tenantSelectorWrapper}
      display="flex"
      flexDirection="column"
      alignItems="stretch"
    >
      <Box style={{ width: '100%', minWidth: 0 }}>
        <CatalogAutocomplete<string, false, true>
          name="tenant-selector"
          label="Tenant"
          options={[...tenantIds]}
          value={tenantIds.includes(tenantId) ? tenantId : undefined}
          onChange={(_event, newValue) => {
            if (newValue !== null && newValue !== undefined) {
              setTenantId(() => newValue);
            }
          }}
          getOptionLabel={v => v}
          disableClearable
        />
      </Box>
    </Box>
  );
}
