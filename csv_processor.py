"""
CSV processing module for company data.

Why Pandas?
- Industry standard for tabular data (used by 80%+ data scientists)
- Efficient memory usage
- Built-in CSV validation
- Easy data transformations
- Handles large datasets efficiently
"""

from pathlib import Path
from typing import List, Optional
import pandas as pd
from loguru import logger

from models import Company, ProcessingResult
from config import settings


class CSVProcessor:
    """
    Robust CSV processor with validation and error handling.
    
    Features:
    - Automatic data validation using Pydantic models
    - Detailed error reporting
    - Support for various CSV formats
    - Data cleaning and normalization
    """
    
    # Required columns for company data
    REQUIRED_COLUMNS = ["name"]
    
    # Standard column mapping (handles different CSV formats)
    COLUMN_MAPPING = {
        "company_name": "name",
        "company": "name",
        "business_name": "name",
        "organization": "name",
        "website_url": "website",
        "web": "website",
        "url": "website",
        "email_address": "email",
        "contact_email": "email",
        "phone_number": "phone",
        "tel": "phone",
        "telephone": "phone",
        "industry_type": "industry",
        "sector": "industry",
        "size": "company_size",
        "employees": "company_size",
        "zip": "postal_code",
        "zipcode": "postal_code",
    }
    
    def __init__(self):
        """Initialize CSV processor."""
        settings.create_directories()
    
    def read_csv(self, file_path: Path) -> ProcessingResult:
        """
        Read and validate CSV file containing company data.
        
        Args:
            file_path: Path to CSV file
            
        Returns:
            ProcessingResult with statistics and any errors
        """
        result = ProcessingResult()
        companies: List[Company] = []
        
        try:
            # Read CSV with pandas
            logger.info(f"Reading CSV file: {file_path}")
            df = pd.read_csv(file_path, encoding='utf-8-sig')  # Handle BOM
            
            result.total_records = len(df)
            logger.info(f"Found {result.total_records} records")
            
            # Normalize column names
            df = self._normalize_columns(df)
            
            # Validate required columns
            missing_cols = set(self.REQUIRED_COLUMNS) - set(df.columns)
            if missing_cols:
                error_msg = f"Missing required columns: {missing_cols}"
                logger.error(error_msg)
                result.add_error(error_msg)
                return result
            
            # Process each row
            for idx, row in df.iterrows():
                try:
                    # Convert row to dict, replacing NaN with None
                    row_dict = row.where(pd.notna(row), None).to_dict()
                    
                    # Create and validate Company model
                    company = Company(**row_dict)
                    companies.append(company)
                    result.add_success()
                    
                except Exception as e:
                    error_msg = f"Row {idx + 2}: {str(e)}"  # +2 for header and 0-index
                    logger.warning(error_msg)
                    result.add_error(error_msg)
            
            # Store validated companies
            self._companies = companies
            logger.success(f"Successfully processed {result.successful}/{result.total_records} companies")
            
        except FileNotFoundError:
            error_msg = f"File not found: {file_path}"
            logger.error(error_msg)
            result.add_error(error_msg)
        
        except pd.errors.EmptyDataError:
            error_msg = "CSV file is empty"
            logger.error(error_msg)
            result.add_error(error_msg)
        
        except Exception as e:
            error_msg = f"Error reading CSV: {str(e)}"
            logger.error(error_msg)
            result.add_error(error_msg)
        
        return result
    
    def write_csv(
        self, 
        companies: List[Company], 
        output_path: Path,
        include_metadata: bool = True
    ) -> ProcessingResult:
        """
        Write company data to CSV file.
        
        Args:
            companies: List of Company objects
            output_path: Path for output CSV file
            include_metadata: Whether to include source/scraped_at columns
            
        Returns:
            ProcessingResult with statistics
        """
        result = ProcessingResult(total_records=len(companies))
        
        try:
            # Convert companies to dictionaries
            data = [company.to_dict() for company in companies]
            df = pd.DataFrame(data)
            
            # Remove metadata columns if requested
            if not include_metadata:
                metadata_cols = ['source', 'scraped_at', 'notes']
                df = df.drop(columns=[col for col in metadata_cols if col in df.columns])
            
            # Ensure output directory exists
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write to CSV
            df.to_csv(output_path, index=False, encoding='utf-8-sig')
            result.successful = len(companies)
            logger.success(f"Wrote {result.successful} companies to {output_path}")
            
        except Exception as e:
            error_msg = f"Error writing CSV: {str(e)}"
            logger.error(error_msg)
            result.add_error(error_msg)
        
        return result
    
    def _normalize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Normalize column names to standard format.
        
        This allows handling CSVs with different column naming conventions.
        """
        # Convert to lowercase and remove extra spaces
        df.columns = df.columns.str.lower().str.strip().str.replace(' ', '_')
        
        # Apply column mapping
        df = df.rename(columns=self.COLUMN_MAPPING)
        
        logger.debug(f"Normalized columns: {list(df.columns)}")
        return df
    
    def get_companies(self) -> List[Company]:
        """Get list of validated companies from last read operation."""
        return getattr(self, '_companies', [])
    
    def validate_and_clean(
        self, 
        input_file: Path, 
        output_file: Optional[Path] = None
    ) -> ProcessingResult:
        """
        Read, validate, and optionally write cleaned data.
        
        This is a convenience method for the common workflow:
        1. Read CSV
        2. Validate all records
        3. Write only valid records to new file
        
        Args:
            input_file: Input CSV file path
            output_file: Optional output path for cleaned data
            
        Returns:
            ProcessingResult with processing statistics
        """
        # Read and validate
        result = self.read_csv(input_file)
        
        # If output path provided and we have valid companies, write them
        if output_file and self.get_companies():
            write_result = self.write_csv(self.get_companies(), output_file)
            
            # Merge results
            if write_result.failed > 0:
                result.errors.extend(write_result.errors)
        
        return result
