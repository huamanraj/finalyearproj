import React from 'react';
import {
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Box,
  Typography,
  Chip,
  Stack,
} from '@mui/material';
import {
  Language as LanguageIcon,
  CheckCircle as CheckIcon,
} from '@mui/icons-material';

interface LanguageSelectorProps {
  availableLanguages: string[];
  selectedLanguage: string;
  onLanguageChange: (language: string) => void;
}

const languageInfo = {
  hindi: {
    name: 'Hindi',
    nativeName: 'हिन्दी',
    script: 'Devanagari',
    flag: '🇮🇳',
  },
  tamil: {
    name: 'Tamil',
    nativeName: 'தமிழ்',
    script: 'Tamil',
    flag: '🇮🇳',
  },
  telugu: {
    name: 'Telugu',
    nativeName: 'తెలుగు',
    script: 'Telugu',
    flag: '🇮🇳',
  },
};

function LanguageSelector({ availableLanguages, selectedLanguage, onLanguageChange }: LanguageSelectorProps) {
  return (
    <Box>
      <Typography variant="subtitle1" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
        <LanguageIcon />
        Select Target Language
      </Typography>
      
      <FormControl fullWidth sx={{ mb: 2 }}>
        <InputLabel id="language-select-label">Target Language</InputLabel>
        <Select
          labelId="language-select-label"
          value={selectedLanguage}
          label="Target Language"
          onChange={(e) => onLanguageChange(e.target.value)}
        >
          {availableLanguages.map((language) => {
            const info = languageInfo[language as keyof typeof languageInfo];
            return (
              <MenuItem key={language} value={language}>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, width: '100%' }}>
                  <span style={{ fontSize: '1.2em' }}>{info.flag}</span>
                  <Box sx={{ flexGrow: 1 }}>
                    <Typography variant="body1">
                      {info.name}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {info.nativeName} • {info.script} script
                    </Typography>
                  </Box>
                </Box>
              </MenuItem>
            );
          })}
        </Select>
      </FormControl>

      {/* Selected Language Preview */}
      {selectedLanguage && (
        <Box sx={{ p: 2, bgcolor: 'action.hover', borderRadius: 1 }}>
          <Stack direction="row" spacing={2} alignItems="center">
            <CheckIcon color="success" />
            <Box>
              <Typography variant="body2" fontWeight="medium">
                Selected: {languageInfo[selectedLanguage as keyof typeof languageInfo].name}
              </Typography>
              <Typography variant="caption" color="text.secondary">
                Your video will be dubbed in {languageInfo[selectedLanguage as keyof typeof languageInfo].nativeName}
              </Typography>
            </Box>
            <Chip
              label={languageInfo[selectedLanguage as keyof typeof languageInfo].script}
              size="small"
              color="primary"
              variant="outlined"
            />
          </Stack>
        </Box>
      )}
    </Box>
  );
}

export default LanguageSelector;