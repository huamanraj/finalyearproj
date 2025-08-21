import apiClient from './apiClient';
import { UploadResponse } from '../../types';

class VideoService {
  async uploadVideo(
    file: File,
    targetLanguage: string,
    onProgress?: (progress: number) => void
  ): Promise<UploadResponse> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('target_language', targetLanguage);

    return apiClient.uploadFile<UploadResponse>(
      '/api/videos/upload',
      formData,
      onProgress
    );
  }

  async validateVideo(file: File): Promise<{ valid: boolean; errors: string[] }> {
    // Client-side validation
    const errors: string[] = [];
    const maxSize = 500 * 1024 * 1024; // 500MB
    const allowedFormats = ['mp4', 'avi', 'mov', 'mkv'];

    // Check file size
    if (file.size > maxSize) {
      errors.push(`File size exceeds ${maxSize / (1024 * 1024)}MB limit`);
    }

    // Check file format
    const fileExtension = file.name.split('.').pop()?.toLowerCase();
    if (!fileExtension || !allowedFormats.includes(fileExtension)) {
      errors.push(`Unsupported format. Allowed: ${allowedFormats.join(', ')}`);
    }

    // Check if file is actually a video (basic check)
    if (!file.type.startsWith('video/')) {
      errors.push('File is not a valid video file');
    }

    return {
      valid: errors.length === 0,
      errors,
    };
  }

  getAcceptedFormats(): string[] {
    return ['mp4', 'avi', 'mov', 'mkv'];
  }

  getMaxFileSize(): number {
    return 500 * 1024 * 1024; // 500MB in bytes
  }

  formatFileSize(bytes: number): string {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  }
}

const videoService = new VideoService();
export default videoService;