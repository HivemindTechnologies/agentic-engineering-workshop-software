/**
 * Env picker (prod | staging). Same UI pattern as TenantSelectorDropdown (CatalogAutocomplete).
 * Env values are static; prod is default; one is always selected.
 */
import { Box, makeStyles } from '@material-ui/core';
import { CatalogAutocomplete } from '@backstage/plugin-catalog-react';
import { ENV_VALUES, type EnvValue, useArchitectureCoordinates } from './ArchitectureCoordinatesContext';

const useStyles = makeStyles(theme => ({
  envPickerWrapper: {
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

export function EnvPickerDropdown() {
  const classes = useStyles();
  const { env, setEnv } = useArchitectureCoordinates();

  return (
    <Box
      className={classes.envPickerWrapper}
      display="flex"
      flexDirection="column"
      alignItems="stretch"
    >
      <Box style={{ width: '100%', minWidth: 0 }}>
        <CatalogAutocomplete<EnvValue, false, true>
          name="env-picker"
          label="Env"
          options={[...ENV_VALUES]}
          value={env}
          onChange={(_event, newValue) => {
            if (newValue !== null && newValue !== undefined) {
              setEnv(() => newValue);
            }
          }}
          getOptionLabel={(v) => v}
          disableClearable
        />
      </Box>
    </Box>
  );
}
