"""
CSV processing service with AI-powered analysis
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple
from sklearn.impute import KNNImputer, SimpleImputer
from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder
from sklearn.experimental import enable_iterative_imputer
from sklearn.impute import IterativeImputer
from sqlalchemy.orm import Session
import hashlib
import logging

from ..models.file import FileUpload, AnalysisResult, ColumnAnalysis
from ..schemas.csv import ColumnAnalysis as ColumnAnalysisSchema, DatasetQualityMetrics

logger = logging.getLogger(__name__)

class CSVService:
    
    @staticmethod
    def calculate_quality_score(df: pd.DataFrame) -> Tuple[int, DatasetQualityMetrics]:
        """Calculate overall dataset quality score (0-100)"""
        score = 100
        recommendations = []
        
        # Check for missing values
        missing_percentage = (df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100
        if missing_percentage > 50:
            score -= 40
            recommendations.append("High missing data detected - consider data collection review")
        elif missing_percentage > 20:
            score -= 20
            recommendations.append("Moderate missing data - imputation recommended")
        elif missing_percentage > 5:
            score -= 10
        
        # Check for duplicates
        duplicate_count = df.duplicated().sum()
        has_duplicates = duplicate_count > 0
        if duplicate_count > len(df) * 0.1:  # More than 10% duplicates
            score -= 25
            recommendations.append("High duplicate rate - data cleaning needed")
        elif has_duplicates:
            score -= 10
            recommendations.append("Duplicates detected - consider removal")
        
        # Check for class imbalance (if target column detected)
        class_imbalance_detected = False
        target_columns = [col for col in df.columns if any(keyword in col.lower() 
                         for keyword in ['target', 'label', 'class', 'outcome', 'y'])]
        
        if target_columns:
            target_col = target_columns[0]
            if df[target_col].dtype == 'object' or df[target_col].nunique() < 10:
                value_counts = df[target_col].value_counts()
                if len(value_counts) > 1:
                    ratio = value_counts.iloc[0] / value_counts.iloc[1]
                    if ratio > 10:  # Severe imbalance
                        class_imbalance_detected = True
                        score -= 15
                        recommendations.append("Severe class imbalance detected")
        
        # Check data types consistency
        for col in df.columns:
            if df[col].dtype == 'object':
                # Check if numeric data is stored as string
                try:
                    pd.to_numeric(df[col].dropna().head(100))
                    score -= 5
                    recommendations.append(f"Column '{col}' appears numeric but stored as text")
                except:
                    pass
        
        return max(0, score), DatasetQualityMetrics(
            overall_score=max(0, score),
            has_duplicates=has_duplicates,
            duplicate_count=int(duplicate_count),
            missing_data_percentage=round(missing_percentage, 2),
            class_imbalance_detected=class_imbalance_detected,
            recommendations=recommendations
        )
    
    @staticmethod
    def analyze_column(df: pd.DataFrame, column_name: str) -> ColumnAnalysisSchema:
        """Enhanced column analysis with AI recommendations"""
        try:
            col = df[column_name]
            data_type = str(col.dtype)
            missing_values = int(col.isnull().sum())
            total_rows = len(df)
            missing_percentage = round((missing_values / total_rows) * 100, 2) if total_rows > 0 else 0
            unique_values = int(col.nunique())
            
            suggestions = []
            recommended_action = None
            confidence_score = 85  # Default confidence
            is_problematic = False
            feature_importance = None
            
            # Calculate basic feature importance (correlation with numeric columns)
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 1 and column_name in numeric_cols:
                correlations = df[numeric_cols].corr()[column_name].abs()
                feature_importance = float(correlations.mean())
            
            # Missing value analysis
            if missing_values > 0:
                is_problematic = True
                if missing_percentage > 50:
                    recommended_action = "drop_column"
                    confidence_score = 90
                    suggestions.extend(["drop_column", "investigate_data_source"])
                elif np.issubdtype(col.dtype, np.number):
                    try:
                        skewness = col.skew()
                        if abs(skewness) > 1:
                            recommended_action = "impute_median"
                            confidence_score = 80
                        else:
                            recommended_action = "impute_mean"
                            confidence_score = 85
                    except Exception:
                        recommended_action = "impute_mean"
                        confidence_score = 70
                    suggestions.extend(["impute_mean", "impute_median", "impute_knn", "impute_iterative"])
                else:
                    recommended_action = "impute_mode"
                    confidence_score = 75
                    suggestions.extend(["impute_mode", "drop_missing_rows"])
            
            # Data type specific suggestions
            if data_type == 'object':
                suggestions.extend(["to_lowercase", "to_uppercase", "trim_whitespace", "remove_special_characters"])
                
                # Check if it's actually a date
                sample_values = col.dropna().head(10).astype(str)
                date_like = any(any(char in val for char in ['-', '/', ':']) for val in sample_values)
                if date_like:
                    suggestions.extend(["convert_to_datetime", "extract_year", "extract_month"])
                    if not recommended_action:
                        recommended_action = "convert_to_datetime"
                        confidence_score = 70
                
                # Categorical encoding suggestions
                if 1 < unique_values <= 50:
                    suggestions.extend(["one_hot_encode", "label_encode"])
                    if not recommended_action:
                        if unique_values <= 10:
                            recommended_action = "one_hot_encode"
                            confidence_score = 85
                        else:
                            recommended_action = "label_encode"
                            confidence_score = 80
            
            elif np.issubdtype(col.dtype, np.number):
                suggestions.extend(["scale_standard", "scale_minmax", "transform_log", "handle_outliers_iqr"])
                
                # Check for outliers
                Q1 = col.quantile(0.25)
                Q3 = col.quantile(0.75)
                IQR = Q3 - Q1
                outliers = ((col < (Q1 - 1.5 * IQR)) | (col > (Q3 + 1.5 * IQR))).sum()
                
                if outliers > len(col) * 0.05:  # More than 5% outliers
                    is_problematic = True
                    if not recommended_action:
                        recommended_action = "handle_outliers_iqr"
                        confidence_score = 75
                
                # Scaling recommendation
                if col.std() > col.mean() * 2:  # High variance
                    if not recommended_action:
                        recommended_action = "scale_standard"
                        confidence_score = 80
            
            # Always add drop option
            suggestions.append("drop_column")
            
            return ColumnAnalysisSchema(
                column_name=column_name,
                data_type=data_type,
                missing_values=missing_values,
                missing_percentage=missing_percentage,
                unique_values=unique_values,
                suggestions=list(dict.fromkeys(suggestions)),  # Remove duplicates
                recommended_action=recommended_action,
                confidence_score=confidence_score,
                is_problematic=is_problematic,
                feature_importance=feature_importance
            )
            
        except Exception as e:
            logger.error(f"Error analyzing column '{column_name}': {e}")
            return ColumnAnalysisSchema(
                column_name=column_name,
                data_type="unknown",
                missing_values=0,
                missing_percentage=0,
                unique_values=0,
                suggestions=["drop_column"],
                recommended_action="drop_column",
                confidence_score=100,
                is_problematic=True
            )
    
    @staticmethod
    def create_file_upload(db: Session, filename: str, file_content: bytes, 
                          user_id: int, storage_path: str) -> FileUpload:
        """Create file upload record with deduplication"""
        file_hash = hashlib.sha256(file_content).hexdigest()
        
        # Check for existing file
        existing_file = db.query(FileUpload).filter(
            FileUpload.file_hash == file_hash,
            FileUpload.user_id == user_id
        ).first()
        
        if existing_file:
            existing_file.storage_path = storage_path
            db.commit()
            return existing_file
        
        file_upload = FileUpload(
            user_id=user_id,
            filename=filename,
            original_filename=filename,
            file_size=len(file_content),
            file_hash=file_hash,
            storage_path=storage_path
        )
        
        db.add(file_upload)
        db.commit()
        db.refresh(file_upload)
        
        return file_upload
    
    @staticmethod
    def process_csv_actions(df: pd.DataFrame, actions: List[Dict[str, Any]]) -> pd.DataFrame:
        """Apply preprocessing actions to DataFrame"""
        processed_df = df.copy()
        
        for action_item in actions:
            column = action_item.get('column')
            action_type = action_item.get('action')
            value = action_item.get('value')
            
            if column not in processed_df.columns:
                continue
            
            try:
                # Column operations
                if action_type == "drop_column":
                    processed_df.drop(columns=[column], inplace=True)
                
                # Missing value operations
                elif action_type == "drop_missing_rows":
                    processed_df.dropna(subset=[column], inplace=True)
                
                elif action_type == "impute_mean" and np.issubdtype(processed_df[column].dtype, np.number):
                    processed_df[column].fillna(processed_df[column].mean(), inplace=True)
                
                elif action_type == "impute_median" and np.issubdtype(processed_df[column].dtype, np.number):
                    processed_df[column].fillna(processed_df[column].median(), inplace=True)
                
                elif action_type == "impute_mode":
                    mode_val = processed_df[column].mode()
                    if len(mode_val) > 0:
                        processed_df[column].fillna(mode_val[0], inplace=True)
                
                elif action_type == "impute_knn" and np.issubdtype(processed_df[column].dtype, np.number):
                    imputer = KNNImputer(n_neighbors=5)
                    processed_df[[column]] = imputer.fit_transform(processed_df[[column]])
                
                elif action_type == "impute_iterative" and np.issubdtype(processed_df[column].dtype, np.number):
                    imputer = IterativeImputer(max_iter=10, random_state=0)
                    processed_df[[column]] = imputer.fit_transform(processed_df[[column]])
                
                # Text operations
                elif action_type == "to_lowercase" and processed_df[column].dtype == 'object':
                    processed_df[column] = processed_df[column].astype(str).str.lower()
                
                elif action_type == "to_uppercase" and processed_df[column].dtype == 'object':
                    processed_df[column] = processed_df[column].astype(str).str.upper()
                
                elif action_type == "trim_whitespace" and processed_df[column].dtype == 'object':
                    processed_df[column] = processed_df[column].astype(str).str.strip()
                
                elif action_type == "remove_special_characters" and processed_df[column].dtype == 'object':
                    processed_df[column] = processed_df[column].astype(str).str.replace(r'[^a-zA-Z0-9\s]', '', regex=True)
                
                # Encoding operations
                elif action_type == "one_hot_encode":
                    if column.lower() == 'summary':
                        continue
                    if processed_df[column].dtype == 'object' or pd.api.types.is_categorical_dtype(processed_df[column]):
                        if processed_df[column].nunique() <= 50:
                            processed_df = pd.get_dummies(processed_df, columns=[column], prefix=column, drop_first=False)
                
                elif action_type == "label_encode":
                    encoder = LabelEncoder()
                    processed_df[column] = encoder.fit_transform(processed_df[column].astype(str))
                
                # Type conversion operations
                elif action_type == "convert_to_numeric":
                    processed_df[column] = pd.to_numeric(processed_df[column], errors='coerce')
                
                elif action_type == "convert_to_datetime":
                    processed_df[column] = pd.to_datetime(processed_df[column], errors='coerce')
                
                # Scaling operations
                elif action_type == "scale_standard" and np.issubdtype(processed_df[column].dtype, np.number):
                    scaler = StandardScaler()
                    processed_df[[column]] = scaler.fit_transform(processed_df[[column]])
                
                elif action_type == "scale_minmax" and np.issubdtype(processed_df[column].dtype, np.number):
                    scaler = MinMaxScaler()
                    processed_df[[column]] = scaler.fit_transform(processed_df[[column]])
                
                # Transformation operations
                elif action_type == "transform_log" and np.issubdtype(processed_df[column].dtype, np.number):
                    processed_df[column] = processed_df[column].apply(lambda x: np.log1p(x) if x >= 0 else x)
                
                elif action_type == "handle_outliers_iqr" and np.issubdtype(processed_df[column].dtype, np.number):
                    Q1 = processed_df[column].quantile(0.25)
                    Q3 = processed_df[column].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    processed_df[column] = np.clip(processed_df[column], lower_bound, upper_bound)
                
                # Datetime feature extraction
                elif 'datetime' in str(processed_df[column].dtype):
                    if action_type == "extract_year":
                        processed_df[f'{column}_year'] = processed_df[column].dt.year
                    elif action_type == "extract_month":
                        processed_df[f'{column}_month'] = processed_df[column].dt.month
                    elif action_type == "extract_day":
                        processed_df[f'{column}_day'] = processed_df[column].dt.day
                    elif action_type == "extract_day_of_week":
                        processed_df[f'{column}_day_of_week'] = processed_df[column].dt.dayofweek
                
            except Exception as e:
                logger.error(f"Error applying action {action_type} to column {column}: {e}")
                continue
        
        return processed_df