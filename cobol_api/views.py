import os
import subprocess
import uuid
from pathlib import Path

from django.conf import settings
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView


class CobolCompilerMixin:
    """Mixin providing COBOL compilation utilities."""
    
    def ensure_work_directory(self):
        """Ensure the COBOL work directory exists."""
        work_dir = Path(settings.COBOL_WORK_DIR)
        work_dir.mkdir(exist_ok=True)
        return work_dir
    
    def get_cobol_source_directory(self):
        """Get the COBOL source directory path."""
        return Path(settings.BASE_DIR) / 'cobol_src'
    
    def list_cobol_files(self):
        """List all available COBOL files in the source directory."""
        cobol_dir = self.get_cobol_source_directory()
        if not cobol_dir.exists():
            return []
        
        cobol_files = []
        for file_path in cobol_dir.glob('*.cbl'):
            cobol_files.append({
                'filename': file_path.name,
                'name': file_path.stem
            })
        return cobol_files
    
    def compile_cobol_from_file(self, filename, program_name=None):
        """
        Compile COBOL source code from file using GnuCOBOL.
        
        Args:
            filename (str): The COBOL filename in cobol_src directory
            program_name (str): Optional program name, generates UUID if not provided
            
        Returns:
            dict: Compilation result with success status, executable path, and any errors
        """
        if not program_name:
            program_name = f"cobol_program_{uuid.uuid4().hex[:8]}"
        
        # Get source file path
        cobol_dir = self.get_cobol_source_directory()
        
        # Check if cobol_src directory exists
        if not cobol_dir.exists():
            return {
                'success': False,
                'error': f'COBOL source directory "{cobol_dir}" does not exist'
            }
        
        source_file_path = cobol_dir / filename
        
        # Check if the specific file exists
        if not source_file_path.exists():
            return {
                'success': False,
                'error': f'COBOL file "{filename}" not found in cobol_src directory'
            }
        
        # Check if it's actually a file (not a directory)
        if not source_file_path.is_file():
            return {
                'success': False,
                'error': f'"{filename}" exists but is not a file'
            }
        
        work_dir = self.ensure_work_directory()
        executable_file = work_dir / program_name
        
        try:
            # Compile with GnuCOBOL using source file from cobol_src
            compile_cmd = [
                settings.COBOL_COMPILER_PATH,
                '-x',  # Generate executable
                '-o', str(executable_file),
                str(source_file_path)
            ]
            
            result = subprocess.run(
                compile_cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                return {
                    'success': True,
                    'executable_path': str(executable_file),
                    'program_name': program_name,
                    'compilation_output': result.stdout,
                    'warnings': result.stderr if result.stderr else None
                }
            else:
                return {
                    'success': False,
                    'error': result.stderr or 'Compilation failed',
                    'compilation_output': result.stdout
                }
                
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'error': 'Compilation timed out after 30 seconds'
            }
        except FileNotFoundError:
            return {
                'success': False,
                'error': f'COBOL compiler not found at {settings.COBOL_COMPILER_PATH}. Please install GnuCOBOL.'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Compilation error: {str(e)}'
            }
    
    def execute_program(self, executable_path, input_data=None):
        """
        Execute a compiled COBOL program.
        
        Args:
            executable_path (str): Path to the executable file
            input_data (str): Optional input data to pass to the program
            
        Returns:
            dict: Execution result with output and any errors
        """
        try:
            if not Path(executable_path).exists():
                return {
                    'success': False,
                    'error': 'Executable file not found'
                }
            
            # Make executable if not already
            os.chmod(executable_path, 0o755)
            
            # Execute the program
            result = subprocess.run(
                [executable_path],
                input=input_data,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            return {
                'success': True,
                'output': result.stdout,
                'error_output': result.stderr if result.stderr else None,
                'return_code': result.returncode
            }
            
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'error': 'Program execution timed out after 30 seconds'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Execution error: {str(e)}'
            }
        finally:
            # Clean up executable
            try:
                if Path(executable_path).exists():
                    Path(executable_path).unlink()
            except Exception:
                pass


class ListCobolFilesView(APIView, CobolCompilerMixin):
    """API endpoint to list available COBOL files."""
    
    def get(self, request):
        """
        List all available COBOL files in the cobol_src directory.
        
        Returns:
        {
            "files": [
                {
                    "filename": "hello.cbl",
                    "name": "hello"
                }
            ]
        }
        """
        try:
            files = self.list_cobol_files()
            return Response({
                'files': files,
                'count': len(files)
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({
                'error': f'Error listing COBOL files: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class CompileCobolView(APIView, CobolCompilerMixin):
    """API endpoint to compile COBOL source code from file."""
    
    def post(self, request):
        """
        Compile COBOL source code from file.
        
        Expected JSON payload:
        {
            "filename": "hello.cbl",
            "program_name": "optional_program_name"
        }
        """
        filename = request.data.get('filename')
        program_name = request.data.get('program_name')
        
        if not filename:
            return Response(
                {'error': 'filename is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        result = self.compile_cobol_from_file(filename, program_name)
        
        if result['success']:
            return Response({
                'message': 'Compilation successful',
                'program_name': result['program_name'],
                'executable_path': result['executable_path'],
                'compilation_output': result.get('compilation_output'),
                'warnings': result.get('warnings')
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'error': result['error'],
                'compilation_output': result.get('compilation_output')
            }, status=status.HTTP_400_BAD_REQUEST)


class ExecuteCobolView(APIView, CobolCompilerMixin):
    """API endpoint to execute a compiled COBOL program."""
    
    def post(self, request):
        """
        Execute a compiled COBOL program.
        
        Expected JSON payload:
        {
            "executable_path": "/path/to/executable",
            "input_data": "optional input data"
        }
        """
        executable_path = request.data.get('executable_path')
        input_data = request.data.get('input_data')
        
        if not executable_path:
            return Response(
                {'error': 'executable_path is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        result = self.execute_program(executable_path, input_data)
        
        if result['success']:
            return Response({
                'message': 'Execution completed',
                'output': result['output'],
                'error_output': result.get('error_output'),
                'return_code': result['return_code']
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'error': result['error']
            }, status=status.HTTP_400_BAD_REQUEST)


class CompileAndRunCobolView(APIView, CobolCompilerMixin):
    """API endpoint to compile and immediately execute COBOL source code from file."""
    
    def post(self, request):
        """
        Compile and execute COBOL source code from file in one step.
        
        Expected JSON payload:
        {
            "filename": "hello.cbl",
            "program_name": "optional_program_name",
            "input_data": "optional input data"
        }
        """
        filename = request.data.get('filename')
        program_name = request.data.get('program_name')
        input_data = request.data.get('input_data')
        
        print('filename: ', filename)
        
        if not filename:
            return Response(
                {'error': 'filename is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # First, compile the code
        compile_result = self.compile_cobol_from_file(filename, program_name)
        
        if not compile_result['success']:
            return Response({
                'stage': 'compilation',
                'error': compile_result['error'],
                'compilation_output': compile_result.get('compilation_output')
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Then execute it
        execute_result = self.execute_program(
            compile_result['executable_path'],
            input_data
        )
        
        response_data = {
            'compilation': {
                'success': True,
                'program_name': compile_result['program_name'],
                'compilation_output': compile_result.get('compilation_output'),
                'warnings': compile_result.get('warnings')
            },
            'execution': {
                'success': execute_result['success'],
                'output': execute_result.get('output'),
                'error_output': execute_result.get('error_output'),
                'return_code': execute_result.get('return_code'),
                'error': execute_result.get('error')
            }
        }
        
        if execute_result['success']:
            return Response(response_data, status=status.HTTP_200_OK)
        else:
            return Response(response_data, status=status.HTTP_400_BAD_REQUEST)