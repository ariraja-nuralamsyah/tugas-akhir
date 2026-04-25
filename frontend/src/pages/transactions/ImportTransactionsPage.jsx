import { useState } from 'react';
import { Upload, FileSpreadsheet, CheckCircle, XCircle, AlertCircle, ArrowLeft, Download } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import Layout from '../../components/layout/Layout';
import Button from '../../components/common/Button';
import Card from '../../components/common/Card';
import financeService from '../../services/financeService';
import { useToast } from '../../context/ToastContext';

const ImportTransactionsPage = () => {
  const navigate = useNavigate();
  const toast = useToast();
  const [file, setFile] = useState(null);
  const [importing, setImporting] = useState(false);
  const [downloading, setDownloading] = useState(false);
  const [result, setResult] = useState(null);
  const [dragActive, setDragActive] = useState(false);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileSelect(e.dataTransfer.files[0]);
    }
  };

  const handleFileSelect = (selectedFile) => {
    // Validate file type
    const validTypes = [
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      'application/vnd.ms-excel'
    ];
    
    if (!validTypes.includes(selectedFile.type) && 
        !selectedFile.name.endsWith('.xlsx') && 
        !selectedFile.name.endsWith('.xls')) {
      toast.error('Format file harus .xlsx atau .xls');
      return;
    }
    
    // Validate file size (max 10MB)
    if (selectedFile.size > 10 * 1024 * 1024) {
      toast.error('Ukuran file maksimal 10MB');
      return;
    }
    
    setFile(selectedFile);
    setResult(null);
  };

  const handleFileInputChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      handleFileSelect(e.target.files[0]);
    }
  };

  const handleImport = async () => {
    if (!file) {
      toast.error('Pilih file Excel terlebih dahulu');
      return;
    }

    try {
      setImporting(true);
      const response = await financeService.importTransactions(file);
      
      setResult(response);
      
      if (response.summary.success_count > 0) {
        toast.success(response.message);
      } else {
        toast.error(response.message);
      }
    } catch (error) {
      const errorMessage = error.data?.message || 'Gagal mengimport transaksi';
      const errors = error.data?.errors || [];

      console.log(error);
      
      // Calculate failed count from errors array
      const failedCount = errors.length;
      
      setResult({
        status: 'error',
        message: errorMessage,
        summary: {
          total_rows: failedCount,
          success_count: 0,
          failed_count: failedCount,
          success_rate: 0
        },
        errors: errors
      });
      
      toast.error(errorMessage);
    } finally {
      setImporting(false);
    }
  };

  const handleReset = () => {
    setFile(null);
    setResult(null);
  };

  const handleDownloadTemplate = async () => {
    try {
      setDownloading(true);
      const response = await financeService.downloadTemplate();
      
      // Create blob and download
      const blob = new Blob([response.data], {
        type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
      });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      const timestamp = new Date().toISOString().split('T')[0].replace(/-/g, '');
      link.download = `template_transaksi_${timestamp}.xlsx`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
      
      toast.success('Template berhasil didownload');
    } catch (error) {
      toast.error(error.data?.message || 'Gagal download template');
      console.error('Error downloading template:', error);
    } finally {
      setDownloading(false);
    }
  };

  const handleBackToTransactions = () => {
    navigate('/transactions');
  };

  return (
    <Layout>
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-4 sm:py-6">
        {/* Header */}
        <div className="mb-4 sm:mb-6">
          <Button
            onClick={handleBackToTransactions}
            variant="outline"
            className="mb-3 sm:mb-4 flex items-center gap-2 w-full sm:w-auto"
          >
            <ArrowLeft className="w-4 h-4" />
            <span className="text-sm sm:text-base">Kembali ke Transaksi</span>
          </Button>
          
          <h1 className="text-2xl sm:text-3xl font-bold text-gray-900 mb-1 sm:mb-2">
            Import Transaksi
          </h1>
          <p className="text-sm sm:text-base text-gray-600">
            Upload file Excel untuk import transaksi secara bulk
          </p>
        </div>

        {/* Download Template */}
        <Card className="mb-4 sm:mb-6">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 sm:gap-4">
            <div className="flex-1">
              <h2 className="text-base sm:text-lg font-semibold text-gray-900">
                1. Download Template
              </h2>
              <p className="text-xs sm:text-sm text-gray-600 mt-1">
                Download template Excel untuk memudahkan input data
              </p>
            </div>
            <Button
              onClick={handleDownloadTemplate}
              variant="primary"
              disabled={downloading}
              className="flex items-center justify-center gap-2 w-full sm:w-auto text-sm sm:text-base"
            >
              <Download className="w-4 h-4" />
              {downloading ? 'Downloading...' : 'Download Template'}
            </Button>
          </div>
        </Card>

        {/* Upload Area */}
        <Card className="mb-4 sm:mb-6">
          <h2 className="text-base sm:text-lg font-semibold text-gray-900 mb-3 sm:mb-4">
            2. Upload File Excel
          </h2>
          
          <div
            className={`
              border-2 border-dashed rounded-lg p-4 sm:p-6 lg:p-8 text-center transition-colors
              ${dragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300'}
              ${file ? 'bg-gray-50' : ''}
            `}
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
          >
            {!file ? (
              <>
                <Upload className="mx-auto h-10 w-10 sm:h-12 sm:w-12 text-gray-400 mb-3 sm:mb-4" />
                <p className="text-sm sm:text-base lg:text-lg font-medium text-gray-900 mb-1 sm:mb-2">
                  Drag & drop file Excel di sini
                </p>
                <p className="text-xs sm:text-sm text-gray-500 mb-3 sm:mb-4">
                  atau klik tombol di bawah untuk memilih file
                </p>
                <input
                  type="file"
                  accept=".xlsx,.xls"
                  onChange={handleFileInputChange}
                  className="hidden"
                  id="file-upload"
                />
                <Button
                  onClick={() => document.getElementById('file-upload').click()}
                  variant="outline"
                  type="button"
                  className="w-full sm:w-auto"
                >
                  Pilih File
                </Button>
                <p className="text-xs text-gray-400 mt-3 sm:mt-4 px-2">
                  Format: .xlsx atau .xls | Maks: 10MB | Maks: 1000 baris
                </p>
              </>
            ) : (
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
                <div className="flex items-center gap-2 sm:gap-3 min-w-0 flex-1">
                  <FileSpreadsheet className="h-8 w-8 sm:h-10 sm:w-10 text-green-600 flex-shrink-0" />
                  <div className="text-left min-w-0 flex-1">
                    <p className="text-sm sm:text-base font-medium text-gray-900 truncate">{file.name}</p>
                    <p className="text-xs sm:text-sm text-gray-500">
                      {(file.size / 1024).toFixed(2)} KB
                    </p>
                  </div>
                </div>
                <Button
                  onClick={handleReset}
                  variant="outline"
                  size="sm"
                  className="w-full sm:w-auto"
                >
                  Ganti File
                </Button>
              </div>
            )}
          </div>
        </Card>

        {/* Import Button */}
        {file && !result && (
          <Card className="mb-4 sm:mb-6">
            <h2 className="text-base sm:text-lg font-semibold text-gray-900 mb-3 sm:mb-4">
              3. Import Data
            </h2>
            <Button
              onClick={handleImport}
              variant="primary"
              disabled={importing}
              className="w-full text-sm sm:text-base"
            >
              {importing ? 'Mengimport...' : 'Import Transaksi'}
            </Button>
          </Card>
        )}

        {/* Import Result */}
        {result && (
          <Card>
            <h2 className="text-base sm:text-lg font-semibold text-gray-900 mb-3 sm:mb-4">
              Hasil Import
            </h2>
            
            {/* Summary */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 sm:gap-4 mb-4 sm:mb-6">
              <div className="bg-blue-50 rounded-lg p-3 sm:p-4">
                <p className="text-xs sm:text-sm text-blue-600 mb-1">Total Baris</p>
                <p className="text-xl sm:text-2xl font-bold text-blue-900">
                  {result.summary.total_rows}
                </p>
              </div>
              
              <div className="bg-green-50 rounded-lg p-3 sm:p-4">
                <div className="flex items-center gap-2 mb-1">
                  <CheckCircle className="w-3 h-3 sm:w-4 sm:h-4 text-green-600" />
                  <p className="text-xs sm:text-sm text-green-600">Berhasil</p>
                </div>
                <p className="text-xl sm:text-2xl font-bold text-green-900">
                  {result.summary.success_count}
                </p>
              </div>
              
              <div className="bg-red-50 rounded-lg p-3 sm:p-4">
                <div className="flex items-center gap-2 mb-1">
                  <XCircle className="w-3 h-3 sm:w-4 sm:h-4 text-red-600" />
                  <p className="text-xs sm:text-sm text-red-600">Gagal</p>
                </div>
                <p className="text-xl sm:text-2xl font-bold text-red-900">
                  {result.summary.failed_count}
                </p>
              </div>
            </div>

            {/* Success Rate */}
            <div className="mb-6">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-gray-700">
                  Success Rate
                </span>
                <span className="text-sm font-bold text-gray-900">
                  {result.summary.success_rate}%
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className={`h-2 rounded-full ${
                    result.summary.success_rate >= 80
                      ? 'bg-green-600'
                      : result.summary.success_rate >= 50
                      ? 'bg-yellow-600'
                      : 'bg-red-600'
                  }`}
                  style={{ width: `${result.summary.success_rate}%` }}
                />
              </div>
            </div>

            {/* Errors */}
            {result.errors && result.errors.length > 0 && (
              <div className="bg-red-50 border border-red-200 rounded-lg p-3 sm:p-4">
                <div className="flex items-center gap-2 mb-2 sm:mb-3">
                  <AlertCircle className="w-4 h-4 sm:w-5 sm:h-5 text-red-600" />
                  <h3 className="text-sm sm:text-base font-semibold text-red-900">
                    Error Details ({result.errors.length})
                  </h3>
                </div>
                <div className="max-h-48 sm:max-h-60 overflow-y-auto">
                  <ul className="space-y-1">
                    {result.errors.map((error, index) => (
                      <li key={index} className="text-xs sm:text-sm text-red-700">
                        • {error}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            )}

            {/* Actions */}
            <div className="flex flex-col sm:flex-row gap-2 sm:gap-3 mt-4 sm:mt-6">
              <Button
                onClick={handleReset}
                variant="outline"
                className="flex-1 w-full text-sm sm:text-base"
              >
                Import Lagi
              </Button>
              <Button
                onClick={handleBackToTransactions}
                variant="primary"
                className="flex-1 w-full text-sm sm:text-base"
              >
                Lihat Transaksi
              </Button>
            </div>
          </Card>
        )}
      </div>
    </Layout>
  );
};

export default ImportTransactionsPage;
